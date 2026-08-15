"""Build the Plan B chewing detector inside the current TouchDesigner project."""

import json


COMP_PATH = "/project1/PLAN_B_ChewDetector"
SOURCE_PATH = "/project1/face_tracking/blend_shapes"
RESULT_PATH = r"D:\Projects\_S32Proj_Modulation\TouchDesigner\Mediapipe_Original\planb_build_result.json"
SAVE_PATH = r"D:\Projects\_S32Proj_Modulation\TouchDesigner\Mediapipe_Original\MediaPipe TouchDesigner_PlanB.toe"


CALLBACKS = r'''# Plan B chewing detector Script CHOP callbacks.

import math


OUTPUT_NAMES = (
    'face_detected',
    'mouth_open_raw',
    'mouth_open',
    'mouth_state',
    'chew_pulse',
    'is_chewing',
    'chew_count',
    'chew_rate',
)


def _initial_state(now):
    return {
        'last_time': now,
        'smoothed': 0.0,
        'is_open': False,
        'open_time': None,
        'last_chew': -1000000.0,
        'count': 0,
        'events': [],
    }


def _parameter(name, fallback):
    parameter = getattr(parent().par, name, None)
    return parameter.eval() if parameter is not None else fallback


def onSetupParameters(scriptOp):
    return


def onPulse(parameter):
    return


def onCook(scriptOp):
    scriptOp.clear()
    scriptOp.numSamples = 1

    now = float(absTime.seconds)
    state = parent().fetch('chew_state', None)
    if not isinstance(state, dict) or 'last_time' not in state:
        state = _initial_state(now)

    test_mode = bool(_parameter('Testmode', False))
    source = op(str(_parameter('Sourceop', '/project1/face_tracking/blend_shapes')))
    channel_names = set()
    if source is not None:
        try:
            channel_names = {channel.name for channel in source.chans()}
        except Exception:
            channel_names = set()

    face_detected = source is not None and 'jawOpen' in channel_names
    raw = float(source['jawOpen'][0]) if face_detected else 0.0
    if test_mode:
        face_detected = True
        raw = float(_parameter('Testmouthopen', 0.0))

    delta = max(0.0, min(now - state['last_time'], 0.25))
    smooth_time = max(float(_parameter('Smoothtime', 0.08)), 0.001)
    alpha = 1.0 - math.exp(-delta / smooth_time) if delta > 0.0 else 1.0
    state['smoothed'] += (raw - state['smoothed']) * alpha
    state['last_time'] = now

    enabled = bool(_parameter('Enabled', True))
    open_threshold = float(_parameter('Openthreshold', 0.18))
    close_threshold = min(float(_parameter('Closethreshold', 0.10)), open_threshold)
    min_duration = max(float(_parameter('Minduration', 0.12)), 0.0)
    max_duration = max(float(_parameter('Maxduration', 1.20)), min_duration)
    cooldown = max(float(_parameter('Cooldown', 0.12)), 0.0)
    activity_hold = max(float(_parameter('Activityhold', 1.00)), 0.0)
    rate_window = max(float(_parameter('Ratewindow', 30.0)), 1.0)

    chew_pulse = 0.0
    if not enabled or not face_detected:
        state['is_open'] = False
        state['open_time'] = None
    elif not state['is_open'] and state['smoothed'] >= open_threshold:
        state['is_open'] = True
        state['open_time'] = now
    elif state['is_open'] and state['smoothed'] <= close_threshold:
        duration = now - state['open_time'] if state['open_time'] is not None else 0.0
        state['is_open'] = False
        state['open_time'] = None
        if min_duration <= duration <= max_duration and now - state['last_chew'] >= cooldown:
            state['count'] += 1
            state['last_chew'] = now
            state['events'].append(now)
            chew_pulse = 1.0

    state['events'] = [event for event in state['events'] if now - event <= rate_window]
    if len(state['events']) >= 2:
        event_span = state['events'][-1] - state['events'][0]
        chew_rate = 60.0 * (len(state['events']) - 1) / event_span if event_span > 0 else 0.0
    else:
        chew_rate = 0.0

    outputs = {
        'face_detected': float(face_detected),
        'mouth_open_raw': raw,
        'mouth_open': state['smoothed'],
        'mouth_state': float(state['is_open']),
        'chew_pulse': chew_pulse,
        'is_chewing': float(now - state['last_chew'] <= activity_hold),
        'chew_count': float(state['count']),
        'chew_rate': chew_rate,
    }

    for name in OUTPUT_NAMES:
        channel = scriptOp.appendChan(name)
        channel[0] = outputs[name]

    parent().store('chew_state', state)
    return
'''


RESET_CALLBACKS = r'''# Reset callback for Plan B chewing detector.

def onValueChange(par, prev):
	return

def onPulse(par):
	if par.name == 'Reset':
		parent().store('chew_state', None)
	return

def onExpressionChange(par, val, prev):
	return

def onExportChange(par, val, prev):
	return

def onEnableChange(par, val, prev):
	return

def onModeChange(par, val, prev):
	return
'''


container = op('/project1')
if container is None:
    raise RuntimeError('Could not find /project1')

existing = op(COMP_PATH)
if existing is not None:
    existing.destroy()

component = container.create(baseCOMP, 'PLAN_B_ChewDetector')
component.nodeX = 850
component.nodeY = 250
component.viewer = True

page = component.appendCustomPage('Chew Detector')
page.appendToggle('Enabled', label='Enabled')
page.appendStr('Sourceop', label='Source CHOP')
page.appendFloat('Openthreshold', label='Open Threshold')
page.appendFloat('Closethreshold', label='Close Threshold')
page.appendFloat('Smoothtime', label='Smooth Time')
page.appendFloat('Minduration', label='Min Cycle Duration')
page.appendFloat('Maxduration', label='Max Cycle Duration')
page.appendFloat('Cooldown', label='Cooldown')
page.appendFloat('Activityhold', label='Chewing Hold')
page.appendFloat('Ratewindow', label='Rate Window')
page.appendPulse('Reset', label='Reset Count')
page.appendToggle('Testmode', label='Test Mode')
page.appendFloat('Testmouthopen', label='Test Mouth Open')

defaults = {
    'Enabled': True,
    'Sourceop': SOURCE_PATH,
    'Openthreshold': 0.18,
    'Closethreshold': 0.10,
    'Smoothtime': 0.08,
    'Minduration': 0.12,
    'Maxduration': 1.20,
    'Cooldown': 0.12,
    'Activityhold': 1.00,
    'Ratewindow': 30.0,
    'Testmode': False,
    'Testmouthopen': 0.0,
}
for name, value in defaults.items():
    parameter = getattr(component.par, name)
    parameter.default = value
    parameter.val = value

callbacks = component.create(textDAT, 'chew_detector_callbacks')
callbacks.text = CALLBACKS
callbacks.nodeX = -260
callbacks.nodeY = 80

detector = component.create(scriptCHOP, 'chew_detector')
detector.par.callbacks = callbacks.path
detector.nodeX = 0
detector.nodeY = 80
detector.viewer = True

for child in list(component.children):
    if (
        child.OPType == 'textDAT'
        and child.name.startswith('chew_detector_callbacks')
        and child != callbacks
        and child.path != detector.par.callbacks.eval()
    ):
        child.destroy()

output = component.create(nullCHOP, 'out1')
output.nodeX = 220
output.nodeY = 80
detector.outputConnectors[0].connect(output.inputConnectors[0])
output.viewer = True
output.display = True

reset_callbacks = component.create(parameterexecuteDAT, 'reset_count')
reset_callbacks.text = RESET_CALLBACKS
reset_callbacks.nodeX = 0
reset_callbacks.nodeY = -80
if hasattr(reset_callbacks.par, 'op'):
    reset_callbacks.par.op = component.path
if hasattr(reset_callbacks.par, 'pars'):
    reset_callbacks.par.pars = 'Reset'
if hasattr(reset_callbacks.par, 'pulse'):
    reset_callbacks.par.pulse = True
if hasattr(reset_callbacks.par, 'active'):
    reset_callbacks.par.active = True

readme = component.create(textDAT, 'README')
readme.text = '''PLAN B Chewing Detector

Source: /project1/face_tracking/blend_shapes -> jawOpen

Output channels:
- face_detected
- mouth_open_raw
- mouth_open
- mouth_state
- chew_pulse
- is_chewing
- chew_count
- chew_rate

A valid chew is one complete open-to-close cycle within the configured duration.
This is intended for interactive use, not medical measurement.
'''
readme.nodeX = -260
readme.nodeY = -80

component.par.opviewer = './out1'
component.store('chew_state', None)
detector.cook(force=True)

if me is not None and me.parent() == container:
    me.name = '_planb_builder'

result = {
    'component': component.path,
    'source': SOURCE_PATH,
    'children': [child.path for child in component.children],
    'parameters': {name: getattr(component.par, name).eval() for name in defaults},
    'output_channels': [channel.name for channel in output.chans()],
    'errors': [child.path for child in component.children if child.errors()],
}
with open(RESULT_PATH, 'w', encoding='utf-8') as result_file:
    json.dump(result, result_file, ensure_ascii=False, indent=2)

project.save(SAVE_PATH)
print('PLAN_B_BUILD_COMPLETE', component.path)
