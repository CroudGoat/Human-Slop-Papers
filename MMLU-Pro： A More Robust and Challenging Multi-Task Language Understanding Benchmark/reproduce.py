import asyncio, json, os, re, tempfile, threading, time, textwrap
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
source = Path('apix.txt').read_text().splitlines(keepends=True)
def lines(a,b):
    return ''.join(source[a-1:b])

exec(lines(39,39)+lines(161,182)+lines(1148,1223))
GLOBAL_QUIT_REQUESTED = False
file_lock = threading.Lock()
async def enforce_start_delay():
    pass

async def test(retries, tmp):
    global args, streaming_request
    args = SimpleNamespace(retry=2,retry_wrong=retries,output_dir=tmp)
    stop_events = {}
    subject = 'fixture'
    dev_df = {subject: []}
    output_res_path = os.path.join(tmp, 'result.json')
    client,tracker = None,Mock()
    tracker.get_flags.return_value = (False, False)
    calls = [[] for _ in range(4)]
    async def streaming_request(client,prompt,input_text,tracker,num,stop_event):
        letter = 'ABC'[len(calls[num])]
        calls[num].append(letter)
        return f'The answer is ({letter})',1
    worker = {}
    exec('def factory(client,tracker,subject,dev_df,output_res_path,stop_events):\n'+textwrap.indent(textwrap.dedent(lines(1327,1520)),'    ')+'    return process_one\n',globals(),worker)
    process_one = worker['factory'](client,tracker,subject,dev_df,output_res_path,stop_events)
    for i, answer in enumerate('ABCD'):
        await process_one(i,dict(category=subject, question_id=i,question=f'Choose {answer}',options=list('ABCD'),answer=answer))
    summary = json.loads(Path(tmp,'fixture_summary.json').read_text())
    saved = json.loads(Path(output_res_path).read_text())
    assert [row['pred'] for row in saved] == list('AAAA' if not retries else 'ABCC')
    assert summary['total']['corr'] == (3 if retries else 1)
    print(json.dumps(dict(retries=retries, calls=calls,summary=summary,saved=saved)))

for r in [0,2,2,0]:
    with tempfile.TemporaryDirectory() as root:
        asyncio.run(test(r,root))
