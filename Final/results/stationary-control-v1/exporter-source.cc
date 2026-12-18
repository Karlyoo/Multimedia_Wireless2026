#include "ns3/core-module.h"
#include "ns3/node-container.h"
#include "ns3/constant-position-mobility-model.h"
#include "ns3/three-gpp-channel-model.h"
#include "ns3/channel-condition-model.h"
#include "ns3/uniform-planar-array.h"
#include "ns3/isotropic-antenna-model.h"
#include "ns3/three-gpp-antenna-model.h"
#include "ns3/three-gpp-spectrum-propagation-loss-model.h"
#include "ns3/spectrum-signal-parameters.h"
#include "ns3/spectrum-value.h"
#include <algorithm>
#include <cmath>
#include <complex>
#include <fstream>
#include <iomanip>
#include <stdexcept>
#include <vector>

using namespace ns3;
using Complex = std::complex<double>;

int main(int argc, char** argv)
{
    uint32_t run = 1;
    std::string route = "xy", output = "pilot";
    CommandLine cmd;
    cmd.AddValue("run", "Channel run", run);
    cmd.AddValue("route", "xy, yx or stationary", route);
    cmd.AddValue("output", "Output file prefix", output);
    cmd.Parse(argc, argv);
    NS_ABORT_MSG_IF(route != "xy" && route != "yx" && route != "stationary", "Invalid route");
    RngSeedManager::SetSeed(20261109);
    RngSeedManager::SetRun(run);
    NodeContainer nodes;
    nodes.Create(2);
    auto ue = CreateObject<ConstantPositionMobilityModel>();
    auto bs = CreateObject<ConstantPositionMobilityModel>();
    ue->SetPosition(Vector(1.1, -.6, 1.73));
    bs->SetPosition(Vector(0, 0, 2.5));
    nodes.Get(0)->AggregateObject(ue);
    nodes.Get(1)->AggregateObject(bs);
    auto model = CreateObject<ThreeGppChannelModel>();
    model->SetAttribute("Frequency", DoubleValue(3.7e9));
    model->SetAttribute("Scenario", StringValue("InH-OfficeMixed"));
    model->SetAttribute("UpdatePeriod", TimeValue(Seconds(.001)));
    model->SetAttribute("ChannelConditionModel", PointerValue(CreateObject<AlwaysLosChannelConditionModel>()));
    model->AssignStreams(1);
    auto tx = CreateObjectWithAttributes<UniformPlanarArray>(
        "NumRows", UintegerValue(1), "NumColumns", UintegerValue(1),
        "AntennaElement", PointerValue(CreateObject<IsotropicAntennaModel>()));
    auto rx = CreateObjectWithAttributes<UniformPlanarArray>(
        "NumRows", UintegerValue(4), "NumColumns", UintegerValue(25),
        "NumVerticalPorts", UintegerValue(4), "NumHorizontalPorts", UintegerValue(25),
        "AntennaElement", PointerValue(CreateObject<ThreeGppAntennaModel>()));
    PhasedArrayModel::ComplexVector txWeights(1), rxWeights(100);
    txWeights[0] = 1;
    for (uint32_t a = 0; a < 100; ++a) rxWeights[a] = 1;
    tx->SetBeamformingVector(txWeights);
    rx->SetBeamformingVector(rxWeights);
    std::vector<double> frequencies;
    for (uint32_t k = 0; k < 100; ++k)
        frequencies.push_back(3.7e9 + (static_cast<double>(k) - 49.5) * 180e3);
    std::vector<Vector> positions;
    for (uint32_t i = 0; i <= 16; ++i)
    {
        const double first = .05 * std::min(i, 8u);
        const double second = .05 * (i > 8 ? i - 8 : 0);
        positions.emplace_back(1.1 + (route == "xy" ? first : second),
                               -.6 + (route == "xy" ? second : first), 1.73);
    }
    for (int i = 15; i >= 0; --i) positions.push_back(positions[i]);
    if (route == "stationary")
        for (auto& position : positions) position = Vector(1.1, -.6, 1.73);
    std::ofstream raw(output + ".bin", std::ios::binary), csv(output + ".csv");
    if (!raw || !csv) throw std::runtime_error("Cannot open output");
    csv << "snapshot,time_s,x_m,y_m,z_m,clusters,channel_generation_s,spectrum_error\n"
        << std::setprecision(17);
    double maxSpectrumError = 0;
    for (uint32_t i = 0; i < positions.size(); ++i)
        Simulator::Schedule(Seconds(i), [&, i]() {
            ue->SetPosition(positions[i]);
            const auto channel = model->GetChannel(ue, bs, tx, rx);
            const auto params = model->GetParams(ue, bs);
            const auto paths = channel->m_channel.GetNumPages();
            NS_ABORT_MSG_IF(channel->m_channel.GetNumRows() != 100 ||
                            channel->m_channel.GetNumCols() != 1 ||
                            params->m_delay.size() < paths, "Invalid dimensions");
            std::vector<Complex> h(10000, 0.0);
            for (uint32_t a = 0; a < 100; ++a)
                for (uint32_t c = 0; c < paths; ++c)
                    for (uint32_t k = 0; k < 100; ++k)
                        h[a * 100 + k] += channel->m_channel(a, 0, c) *
                            std::polar(1.0, -2 * M_PI * frequencies[k] * params->m_delay[c]);
            double spectrumError = -1;
            if (i == 0 || i + 1 == positions.size())
            {
                auto signal = Create<SpectrumSignalParameters>();
                signal->psd = Create<SpectrumValue>(Create<SpectrumModel>(frequencies));
                *signal->psd = 1.0;
                auto spectrum = CreateObject<ThreeGppSpectrumPropagationLossModel>();
                spectrum->SetChannelModel(model);
                params->m_cachedRbWidth = 0;
                const auto result = spectrum->CalcRxPowerSpectralDensity(signal, ue, bs, tx, rx);
                spectrumError = 0;
                for (uint32_t port = 0; port < 100; ++port)
                    for (uint32_t k = 0; k < 100; ++k)
                    {
                        const auto value = h[rx->ArrayIndexFromPortIndex(port, 0) * 100 + k];
                        const double error = std::abs(value - (*result->spectrumChannelMatrix)(port, 0, k));
                        NS_ABORT_MSG_IF(error > 1e-9 * std::max(1.0, std::abs(value)), "Spectrum mismatch");
                        spectrumError = std::max(spectrumError, error);
                    }
                maxSpectrumError = std::max(maxSpectrumError, spectrumError);
            }
            for (const auto value : h)
            {
                NS_ABORT_MSG_IF(!std::isfinite(value.real()) || !std::isfinite(value.imag()), "Nonfinite response");
                const double pair[] = {value.real(), value.imag()};
                raw.write(reinterpret_cast<const char*>(pair), sizeof(pair));
            }
            csv << i << ',' << Simulator::Now().GetSeconds() << ',' << positions[i].x << ','
                << positions[i].y << ',' << positions[i].z << ',' << paths << ','
                << channel->m_generatedTime.GetSeconds() << ',' << spectrumError << '\n';
        });
    Simulator::Run();
    Simulator::Destroy();
    if (!raw || !csv) throw std::runtime_error("Output write failure");
    std::cout << "PASS export snapshots=" << positions.size()
              << " max_spectrum_error=" << maxSpectrumError << '\n';
}
