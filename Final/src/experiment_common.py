import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
NS3 = Path('/home/karl/projects/ns-3.48-nr')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2) + '\n')


def build(folder):
    source = ROOT / 'src/static-map.cc'
    executable = Path(tempfile.mkdtemp(prefix='final-static-')) / 'static-map'
    command = ['/usr/bin/g++-12', '-B/usr/bin/', '-std=c++23', '-O2',
               '-DNS3_ASSERT_ENABLE', '-DNS3_LOG_ENABLE', f'-I{NS3}/build/include',
               '-I/usr/include/eigen3', str(source), f'-L{NS3}/build/lib',
               f'-Wl,-rpath,{NS3}/build/lib', '-Wl,-rpath-link,/usr/lib/x86_64-linux-gnu',
               *[f'-lns3.48-{m}-default' for m in ['spectrum', 'propagation', 'mobility', 'network', 'antenna', 'core']],
               '-o', str(executable)]
    with (folder / 'compile.log').open('w') as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    (folder / 'exporter-source.cc').write_bytes(source.read_bytes())
    return executable, dict(source_sha256=sha(source), compile_command=command,
                            executable_sha256=sha(executable),
                            ns3_revision=subprocess.check_output(['git', '-C', str(NS3), 'rev-parse', 'HEAD'], text=True).strip(),
                            ns3_dirty=subprocess.check_output(['git', '-C', str(NS3), 'status', '--short'], text=True),
                            libraries={m: sha(NS3 / f'build/lib/libns3.48-{m}-default.so') for m in ['spectrum', 'propagation', 'mobility', 'network', 'antenna', 'core']})
