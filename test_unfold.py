#!/usr/bin/env python3
"""Test: the key in Python.
Same Mode 4 blocks as JS — proves language independence."""

import json
from core import nav, read, unfold, RT

# ============ TEST TREE ============
# Same tree as JS test — self-contained, no external files.

tree = {
    '_': 'root',
    '1': {
        '_': 'life',
        '2': {
            '_': 'animals',
            '1': {'_': 'mammals'},
            '3': {'_': 'birds'},
        },
        '4': {'_': 'plants'},
    },
    '5': {
        '_': 'matter',
        '1': {'_': 'solid'},
        '2': {'_': 'liquid'},
        '3': {'_': 'gas'},
    },
}

# ============ MODE 4 BLOCKS (identical to JS) ============

BSP_PARSE = {
    '_': 'Parse semantic number into walk digits and whole',
    '1': {'_': 'split $address .'},
    '2': {'_': 'get #1 0'},
    '3': {'_': 'get #1 1'},
    '4': {'_': 'eq #2 0'},
    '5': {'_': 'if #4', '1': 'chars #3', '2': 'chars #2'},
    '6': {'_': 'if #4', '1': 'int 0', '2': 'len #2'},
}

BSP_SPINDLE = {
    '_': 'Spindle — path chain, wide to specific',
    '1': {'_': 'let whole $whole'},
    '2': {'_': 'each $walkDigits',
        '1': 'nav $node $item',
        '2': 'let node #1',
        '3': 'read #1',
        '4': 'sub $whole $i',
        '5': 'sub #4 1',
        '6': {'_': 'if #3', '1': 'arr #5 #3', '2': 'arr'},
        '7': 'return #6',
    },
}

BSP_RING = {
    '_': 'Ring — siblings at terminal parent',
    '1': {'_': 'init $walkDigits'},
    '2': {'_': 'last $walkDigits'},
    '3': {'_': 'let terminal #2'},
    '4': {'_': 'join #1 .'},
    '5': {'_': 'nav $tree #4'},
    '6': {'_': 'let parent #5'},
    '7': {'_': 'range 10'},
    '8': {'_': 'each #7',
        '1': 'eq $item $terminal',
        '2': 'nav $parent $item',
        '3': 'exists #2',
        '4': 'not #1',
        '5': 'and #3 #4',
        '6': 'read #2',
        '7': 'isobj #2',
        '8': {'_': 'if #5', '1': 'arr $item #6 #7', '2': 'arr'},
        '9': 'return #8',
    },
}

BSP_DIR = {
    '_': 'Dir — subtree from endpoint',
    '1': {'_': 'join $walkDigits .'},
    '2': {'_': 'nav $tree #1'},
}

BSP_POINT = {
    '_': 'Point — single node at pscale',
    '1': {'_': 'each $walked',
        '1': 'get $item 0',
        '2': 'eq #1 $pscale',
        '3': {'_': 'if #2', '1': 'id $item'},
        '4': 'return #3',
    },
    '2': {'_': 'len #1'},
    '3': {'_': 'if #2', '1': 'get #1 0', '2': 'last $walked'},
}

BSP_DISC_WALK = {
    '_': 'Recursive disc walk — collect all nodes at target depth',
    '1': 'eq $depth $target',
    '2': 'read $node',
    '3': 'arr $path #2',
    '4': {'_': 'guard #1 arr #3'},
    '5': 'leaf $node',
    '6': {'_': 'guard #5 arr'},
    '7': 'range 10',
    '8': {'_': 'concat #7',
        '1': 'nav $node $item',
        '2': 'exists #1',
        '3': 'not #2',
        '4': {'_': 'guard #3 arr'},
        '5': 'len $path',
        '6': {'_': 'if #5', '1': 'cat $path . $item', '2': 'id $item'},
        '7': 'add $depth 1',
        '8': 'call $discWalk node #1 depth #7 path #6',
        '9': 'return #8',
    },
    '9': {'_': 'return #8'},
}

TWIST_CHECK = {
    '_': 'Check if twist should continue looping',
    '1': 'nav $response stop_reason',
    '2': 'eq #1 tool_use',
    '3': 'eq #1 pause_turn',
    '4': 'or #2 #3',
}

TWIST_EXTRACT = {
    '_': 'Extract tool_use blocks from response content',
    '1': {'_': 'each $content',
        '1': 'nav $item type',
        '2': 'eq #1 tool_use',
        '3': {'_': 'if #2', '1': 'id $item'},
        '4': 'return #3',
    },
}

TWIST_MESSAGES = {
    '_': 'Build tool results and append to message history',
    '1': {'_': 'each $tools',
        '1': 'nav $item id',
        '2': 'get $results $i',
        '3': 'obj type tool_result tool_use_id #1 content #2',
        '4': 'return #3',
    },
    '2': 'obj role assistant content $content',
    '3': 'obj role user content #1',
    '4': 'push $messages #2 #3',
}

# ============ HELPERS ============

passed = 0
failed = 0

def check(label, match):
    global passed, failed
    if match:
        print(f'  ✓ {label}')
        passed += 1
    else:
        print(f'  ✗ {label}')
        failed += 1

def parse(addr):
    r = unfold(BSP_PARSE, {'address': str(addr)})
    return r['5'], r['6']

def do_spindle(addr):
    walk_digits, whole = parse(addr)
    r = unfold(BSP_SPINDLE, {
        'walkDigits': walk_digits, 'whole': whole,
        'tree': tree, 'node': tree,
    })
    walked = r['2'] or []
    nodes = []
    rt = read(tree)
    if rt:
        nodes.append([whole, rt])
    for x in walked:
        if isinstance(x, list) and len(x) == 2:
            nodes.append(x)
    return nodes

# ============ TEST: NAV + READ ============

print('=== NAV + READ ===')
check('nav root', nav(tree, '') is tree)
check('nav null path', nav(tree, None) is tree)
check('nav depth 1', read(nav(tree, '1')) == 'life')
check('nav depth 2', read(nav(tree, '1.2')) == 'animals')
check('nav depth 3', read(nav(tree, '1.2.1')) == 'mammals')
check('nav miss', nav(tree, '9') is None)
check('read string', read('hello') == 'hello')
check('read obj', read({'_': 'test'}) == 'test')
check('read null', read(None) is None)

# ============ TEST: RT ============

print('\n=== RT ===')
check('split', RT['split']('a.b.c', '.') == ['a','b','c'])
check('chars', RT['chars']('abc') == ['a','b','c'])
check('join', RT['join'](['a','b'], '.') == 'a.b')
check('cat', RT['cat']('a','b','c') == 'abc')
check('arr', len(RT['arr'](1,2,3)) == 3)
check('obj', RT['obj']('a', 1, 'b', 2)['b'] == 2)
check('push', len(RT['push']([1,2], 3, 4)) == 4)
check('get', RT['get']([10,20,30], 1) == 20)
check('len', RT['len']([1,2]) == 2)
check('last', RT['last']([1,2,3]) == 3)
check('init', len(RT['init']([1,2,3])) == 2)
check('range', RT['range'](3) == ['0','1','2'])
check('int', RT['int']('42') == 42)
check('add', RT['add'](2, 3) == 5)
check('sub', RT['sub'](5, 3) == 2)
check('eq', RT['eq'](1, 1) == True)
check('neq', RT['neq'](1, 2) == True)
check('not', RT['not'](False) == True)
check('and', RT['and'](True, True) == True)
check('or', RT['or'](False, True) == True)
check('exists', RT['exists'](0) == True)
check('exists null', RT['exists'](None) == False)
check('isobj', RT['isobj']({}) == True)
check('leaf', RT['leaf']('x') == True)
check('id', RT['id'](42) == 42)

# ============ TEST: SPINDLE ============

print('\n=== SPINDLE ===')
sp = do_spindle('0.121')
check('spindle(0.121) — 4 nodes', len(sp) == 4)
check('first is root', sp[0][1] == 'root')
check('second is life', sp[1][1] == 'life')
check('third is animals', sp[2][1] == 'animals')
check('fourth is mammals', sp[3][1] == 'mammals')

sp2 = do_spindle('0.52')
check('spindle(0.52) — 3 nodes', len(sp2) == 3)
check('walks matter→liquid', sp2[2][1] == 'liquid')

# ============ TEST: RING ============

print('\n=== RING ===')
walk_digits, _ = parse('0.52')
r = unfold(BSP_RING, {'walkDigits': walk_digits, 'tree': tree})
siblings = [x for x in (r.get('8') or []) if isinstance(x, list) and len(x) == 3]
check('ring(0.52) — 2 siblings', len(siblings) == 2)
names = sorted(s[1] for s in siblings)
check('ring has solid + gas', 'solid' in names and 'gas' in names)

# ============ TEST: DIR ============

print('\n=== DIR ===')
walk_digits, _ = parse('0.12')
r = unfold(BSP_DIR, {'walkDigits': walk_digits, 'tree': tree})
subtree = r['2']
check('dir(0.12) is animals', read(subtree) == 'animals')
check('dir has children', subtree.get('1') is not None)

# ============ TEST: POINT ============

print('\n=== POINT ===')
walked = do_spindle('0.121')
for ps, expected in [(-1, 'life'), (-2, 'animals'), (0, 'root')]:
    r = unfold(BSP_POINT, {'walked': walked, 'pscale': ps})
    check(f'point(0.121, {ps}) = {expected}', r['3'][1] == expected)

# ============ TEST: DISC ============

print('\n=== DISC ===')
nodes = unfold(BSP_DISC_WALK, {
    'node': tree, 'depth': 0, 'target': 1, 'path': '', 'discWalk': BSP_DISC_WALK,
})
check('disc depth 1 — 2 nodes', isinstance(nodes, list) and len(nodes) == 2)
texts = sorted(n[1] for n in nodes)
check('disc has life + matter', 'life' in texts and 'matter' in texts)

d2 = unfold(BSP_DISC_WALK, {
    'node': tree, 'depth': 0, 'target': 2, 'path': '', 'discWalk': BSP_DISC_WALK,
})
check('disc depth 2 — 5 nodes', isinstance(d2, list) and len(d2) == 5)

# ============ TEST: TWIST ============

print('\n=== TWIST_CHECK ===')
check('tool_use → continue',
    unfold(TWIST_CHECK, {'response': {'stop_reason': 'tool_use'}})['4'] == True)
check('pause_turn → continue',
    unfold(TWIST_CHECK, {'response': {'stop_reason': 'pause_turn'}})['4'] == True)
check('end_turn → stop',
    unfold(TWIST_CHECK, {'response': {'stop_reason': 'end_turn'}})['4'] == False)

print('\n=== TWIST_EXTRACT ===')
content = [
    {'type': 'text', 'text': 'hi'},
    {'type': 'tool_use', 'id': 'tu_1', 'name': 'read', 'input': {}},
    {'type': 'tool_use', 'id': 'tu_2', 'name': 'write', 'input': {}},
]
tools = unfold(TWIST_EXTRACT, {'content': content})['1']
check('extracts 2 tools', len(tools) == 2)
check('first id', tools[0]['id'] == 'tu_1')

print('\n=== TWIST_MESSAGES ===')
tools = [
    {'type': 'tool_use', 'id': 'tu_1', 'name': 'read'},
    {'type': 'tool_use', 'id': 'tu_2', 'name': 'write'},
]
results = ['result_1', 'result_2']
messages = [{'role': 'user', 'content': 'go'}]
built = unfold(TWIST_MESSAGES, {
    'tools': tools, 'results': results,
    'content': content, 'messages': messages,
})
check('2 tool_results', len(built['1']) == 2)
check('tool_result type', built['1'][0]['type'] == 'tool_result')
check('3 messages', len(built['4']) == 3)
check('assistant + user', built['4'][1]['role'] == 'assistant' and built['4'][2]['role'] == 'user')

# ============ CROSS-KITCHEN ============

print('\n=== CROSS-KITCHEN ===')
import subprocess
js_out = subprocess.run(['node', 'test-unfold.js'], capture_output=True, text=True, cwd='/Users/davidpinto/Projects/seaurchin').stdout
# If JS tests pass, both kitchens agree on the same tree with the same blocks
js_pass = '0 failed' in js_out.split('SUMMARY')[1] if 'SUMMARY' in js_out else False
import re
m = re.search(r'(\d+) passed', js_out)
js_count = int(m.group(1)) if m else 0
check(f'JS kitchen passes ({js_count} tests)', js_pass and js_count > 0)

# ============ SUMMARY ============

print(f'\n=== SUMMARY: {passed} passed, {failed} failed ===')
