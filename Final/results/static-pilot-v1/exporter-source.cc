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
#include <cmath>
#include <complex>
#include <fstream>
#include <iomanip>
#include <stdexcept>
#include <vector>

using namespace ns3;
using Complex = std::complex<double>;

std::vector<Complex> Evaluate(uint32_t seed, double x, double y, bool check, double& maxError)
{
    RngSeedManager::SetSeed(seed);
    RngSeedManager::SetRun(1);
    NodeContainer nodes;
    nodes.Create(2);
    auto ue = CreateObject<ConstantPositionMobilityModel>();
    auto bs = CreateObject<ConstantPositionMobilityModel>();
    ue->SetPosition(Vector(x, y, 1.73));
    bs->SetPosition(Vector(0, 0, 2.5));
    nodes.Get(0)->AggregateObject(ue);
    nodes.Get(1)->AggregateObject(bs);
    auto model = CreateObject<ThreeGppChannelModel>();
    model->SetAttribute("Frequency", DoubleValue(3.7e9));
    model->SetAttribute("Scenario", StringValue("InH-OfficeMixed"));
    model->SetAttribute("ChannelConditionModel", PointerValue(CreateObject<AlwaysLosChannelConditionModel>()));
    model->AssignStreams(1);
    auto tx = CreateObjectWithAttributes<UniformPlanarArray>(
        "NumRows", UintegerValue(1), "NumColumns", UintegerValue(1),
        "AntennaElement", PointerValue(CreateObject<IsotropicAntennaModel>()));
    auto rx = CreateObjectWithAttributes<UniformPlanarArray>(
        "NumRows", UintegerValue(4), "NumColumns", UintegerValue(25),
        "NumVerticalPorts", UintegerValue(4), "NumHorizontalPorts", UintegerValue(25),
        "AntennaElement", PointerValue(CreateObject<ThreeGppAntennaModel>()));
    PhasedArrayModel::ComplexVector tw(1), rw(100);
    tw[0] = 1;
    for (uint32_t i = 0; i < 100; ++i) rw[i] = 1;
    tx->SetBeamformingVector(tw);
    rx->SetBeamformingVector(rw);
    std::vector<double> frequencies;
    for (uint32_t k = 0; k < 100; ++k)
        frequencies.push_back(3.7e9 + (static_cast<double>(k) - 49.5) * 180e3);
    const auto channel = model->GetChannel(ue, bs, tx, rx);
    const auto params = model->GetParams(ue, bs);
    const auto paths = channel->m_channel.GetNumPages();
    NS_ABORT_MSG_IF(channel->m_channel.GetNumRows() != 100 || channel->m_channel.GetNumCols() != 1 ||
                    params->m_delay.size() < paths, "Invalid channel dimensions");
    std::vector<Complex> h(10000, 0.0);
    for (uint32_t a = 0; a < 100; ++a)
        for (uint32_t c = 0; c < paths; ++c)
            for (uint32_t k = 0; k < 100; ++k)
                h[a * 100 + k] += channel->m_channel(a, 0, c) *
                    std::polar(1.0, -2 * M_PI * frequencies[k] * params->m_delay[c]);
    if (check)
    {
        auto signal = Create<SpectrumSignalParameters>();
        signal->psd = Create<SpectrumValue>(Create<SpectrumModel>(frequencies));
        *signal->psd = 1.0;
        auto spectrum = CreateObject<ThreeGppSpectrumPropagationLossModel>();
        spectrum->SetChannelModel(model);
        params->m_cachedRbWidth = 0;
        const auto result = spectrum->CalcRxPowerSpectralDensity(signal, ue, bs, tx, rx);
        for (uint32_t port = 0; port < 100; ++port)
            for (uint32_t k = 0; k < 100; ++k)
            {
                const auto value = h[rx->ArrayIndexFromPortIndex(port, 0) * 100 + k];
                const double error = std::abs(value - (*result->spectrumChannelMatrix)(port, 0, k));
                NS_ABORT_MSG_IF(error > 1e-9 * std::max(1.0, std::abs(value)), "Spectrum mismatch");
                maxError = std::max(maxError, error);
            }
    }
    std::vector<Complex> subarray;
    for (uint32_t row = 0; row < 4; ++row)
        for (uint32_t col = 0; col < 8; ++col)
            for (uint32_t k = 0; k < 100; ++k)
            {
                const auto value = h[(row * 25 + col) * 100 + k];
                NS_ABORT_MSG_IF(!std::isfinite(value.real()) || !std::isfinite(value.imag()), "Nonfinite channel");
                subarray.push_back(value);
            }
    Simulator::Destroy();
    return subarray;
}

int main(int argc, char** argv)
{
    uint32_t seed = 20261109;
    std::string positions, output;
    CommandLine cmd;
    cmd.AddValue("seed", "Environment seed", seed);
    cmd.AddValue("positions", "Whitespace-separated x y coordinates", positions);
    cmd.AddValue("output", "Output binary prefix", output);
    cmd.Parse(argc, argv);
    std::ifstream input(positions);
    std::ofstream raw(output + ".bin", std::ios::binary);
    if (!input || !raw) throw std::runtime_error("Cannot open input/output");
    std::vector<std::pair<double, double>> points;
    double x, y;
    while (input >> x >> y) points.emplace_back(x, y);
    NS_ABORT_MSG_IF(points.empty(), "No coordinates");
    double maxError = 0;
    for (size_t i = 0; i < points.size(); ++i)
    {
        const auto h = Evaluate(seed, points[i].first, points[i].second,
                                i == 0 || i == points.size()/2 || i + 1 == points.size(), maxError);
        for (const auto value : h)
        {
            const double pair[] = {value.real(), value.imag()};
            raw.write(reinterpret_cast<const char*>(pair), sizeof(pair));
        }
    }
    if (!raw) throw std::runtime_error("Output write failed");
    std::ofstream metadata(output + ".check.json");
    metadata << std::setprecision(17) << "{\"seed\":" << seed << ",\"run\":1,\"positions\":"
             << points.size() << ",\"antennas\":32,\"tones\":100,\"spectrum_checks\":3,\"max_spectrum_error\":"
             << maxError << "}\n";
    std::cout << "PASS static map seed=" << seed << " positions=" << points.size()
              << " spectrum_error=" << maxError << '\n';
}
