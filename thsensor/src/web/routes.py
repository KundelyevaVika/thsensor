import asyncio

from microdot import Microdot, Response, send_file, redirect
from microdot.auth import BasicAuth
from microdot.utemplate import Template

from commands.ap import AP
from identity import DEVICE_ID
from models.settings import Settings, Admin
from version import VERSION
import machine

# there are 3 places to write smth:
# - 2 forms: administrator to fill in a form and settings to enter settings
# - 1 browser window: asks for login and password

# Microdot - web-framework for Python and MicroPython
app = Microdot()
Response.default_content_type = 'text/html'
Template.initialize(template_dir='web/templates')
# enter with login and password
auth = BasicAuth()

# @decorator - function-sticker, which says what should program do with this function (otherwise it won't
# be called

# call this func when username and password are needed to be checked
# send request -> browser responds -> check if the same
@auth.authenticate
async def verify(request, username, password):
    # request - request from browser to Device, app - Microdot web app that processes the request
    admin = request.app.context.settings.admin
    if admin.username is not None and username == admin.username \
            and password == admin.password:
        return username


# call this func each time another page is opened
# if no administrator - go to setup
@app.before_request
async def require_setup(request):
    # check if page is already on setup or is static (css)
    is_open = request.path == '/setup' or request.path.startswith('/static/')
    # if not, then check if no username
    if not is_open and request.app.context.settings.admin.username is None:
        return redirect('/setup')


# call this func each time address '/' is opened
# create main page
@app.get('/')
async def index(request):
    ctx = request.app.context
    items = [
        ('Device ID', DEVICE_ID),
        ('Network', AP(ctx).ssid()),
        ('Version', VERSION),
    ]
    return Template('index.html').render(title='Smart device', items=items)


# call this func each time address '/static/<path:path>' is opened
# gives static files - css f.e.
@app.get('/static/<path:path>')
async def static(request, path):
    # so no one could get to the settings file and change password
    if '..' in path:
        return 'Not found', 404
    try:
        return send_file(f'web/static/{path}', max_age=86400)
    except OSError:
        return 'Not found', 404


# draw the first setup page (enter username, password...)
def setup_page(error=None):
    return Template('setup.html').render(title='First setup', error=error)


# if no admin - go to setup page, if there is - go to main
@app.get('/setup')
async def setup_form(request):
    if request.app.context.settings.admin.username is not None:
        return redirect('/')
    return setup_page()


# call this func each time there's data to send and it sends it to address '/setup'
# set admin's username and password
@app.post('/setup')
async def setup_save(request):
    settings = request.app.context.settings
    if settings.admin.username is not None:
        return redirect('/')
    try:
        settings.admin = Admin(
            username=request.form.get('username', ''),
            password=request.form.get('password', ''),
        )
    except ValueError as ex:
        return setup_page(error=str(ex))
    return redirect('/')


# give settings info except passwords
def form_values(settings: Settings) -> dict:
    def s(v):
        return '' if v is None else str(v)
    return {
        'wifi.ssid': s(settings.wifi.ssid),
        'wifi.timeout': s(settings.wifi.timeout),
        'mqtt.broker': s(settings.mqtt.broker),
        'mqtt.port': s(settings.mqtt.port),
        'mqtt.username': s(settings.mqtt.username),
        'mqtt.tls': settings.mqtt.tls,
        'mqtt.topic_prefix': s(settings.mqtt.topic_prefix),
        'units': settings.units,
        'ntp.server': s(settings.ntp.server),
        'measurement.interval': s(settings.measurement.interval),
    }


# str to int
def to_int(form, key, label):
    try:
        return int(form.get(key, ''))
    except ValueError:
        raise ValueError(f'{label} must be a number.')


# create new Settings object with info from formular
def build_settings(current: Settings, form) -> Settings:
    data = current.model_dump()

    def text(key):
        value = form.get(key, '').strip()
        return value if value else None

    data['wifi']['ssid'] = text('wifi.ssid')
    data['wifi']['timeout'] = to_int(form, 'wifi.timeout', 'WiFi timeout')

    data['mqtt']['broker'] = text('mqtt.broker')
    data['mqtt']['port'] = to_int(form, 'mqtt.port', 'MQTT port')
    data['mqtt']['username'] = text('mqtt.username')
    data['mqtt']['tls'] = 'mqtt.tls' in form       # checkbox
    data['mqtt']['topic_prefix'] = text('mqtt.topic_prefix')

    data['units'] = form.get('units', '')
    data['ntp']['server'] = text('ntp.server')
    data['measurement']['interval'] = to_int(form, 'measurement.interval', 'Measurement interval')

    # if no password - password is the same
    for section in ('wifi', 'mqtt', 'ap'):
        password = form.get(f'{section}.password', '')
        if password:
            data[section]['password'] = password

    # all validators work for settings class when initializing new object of Settings class
    return Settings(**data)


# create settings page
def settings_page(values, error=None, commissioned=False):
    return Template('settings.html').render(title='Settings',
                                            values=values, error=error, commissioned=commissioned)


@app.get('/settings')
# auth - check if browser sent right username and password: sends request to browser using func above "verify"
@auth
# show page with current settings
async def settings_form(request):
    ctx = request.app.context
    error = ctx.commissioning_error
    ctx.commissioning_error = None
    return settings_page(form_values(ctx.settings), error, ctx.commissioned)


@app.post('/settings')
@auth
# save settings to memory
async def settings_save(request):
    ctx = request.app.context
    try:
        new_settings = build_settings(ctx.settings, request.form)
    # if error - show settings form again
    except (ValueError, TypeError) as ex:
        values = {k: request.form.get(k, '') for k in form_values(ctx.settings)}
        values['mqtt.tls'] = 'mqtt.tls' in request.form
        return settings_page(values, str(ex))

    # save only to memory, not to file
    ctx.settings = new_settings
    # wait but don't block, then close
    asyncio.create_task(shutdown_later(request.app))
    # show info page while waiting
    return Template('commissioning.html').render(title='Commissioning',
                                                 ssid=AP(ctx).ssid())

@app.post('/restart')
@auth
# restart device after successful commissioning
async def restart(request):
    # restart with delay, so the browser gets the page first
    asyncio.create_task(reset_later())
    return Template('restart.html').render(title='Restart')

# wait 1 sec, then hard reset
async def reset_later():
    await asyncio.sleep(1)
    machine.reset()

# wait 1 sec
async def shutdown_later(server):
    await asyncio.sleep(1)
    server.shutdown()
