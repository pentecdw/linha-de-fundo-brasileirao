"""Atualiza o snapshot do site após a importação e revisão dos elencos."""
import json
import subprocess,sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
data = json.loads((root/'scripts/brasileirao_base.json').read_text(encoding='utf-8'))
assert len(data['teams']) == 20
assert data['currency'] == 'EUR'
assert not data['unresolved_player_ids'], 'Resolva os vínculos de clube antes de publicar.'
(root/'assets/data.js').write_text('window.BRASILEIRAO_DATA = '+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
subprocess.run([sys.executable,str(root/'scripts/reavaliar.py')],check=True)
print('Snapshot do site atualizado e valores/OVRs v2 reaplicados.')
