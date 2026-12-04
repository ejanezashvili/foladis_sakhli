"""The app icon of ფოლადის სახლი on phones and computers (home screen / installed app) - D-26.

Odoo 19 has no setting for it: the web app manifest, the iPhone icon and the offline page use Odoo's own
pictures. Here: the manifest lists the company's icon (static/img/app_icon, the four-square mark on dark
blue), the offline page shows it, and the addresses iPhones ask for on their own (/apple-touch-icon.png)
lead to it. The <link rel="apple-touch-icon"> of every page: views/app_icon_templates.xml.
"""
from odoo import http
from odoo.addons.web.controllers.webmanifest import WebManifest

ICON = '/steelhouse_task_flow/static/img/app_icon/app_icon_%s.png'
COLOR = '#0f2a4a'


class ShWebManifest(WebManifest):

    def _get_webmanifest(self):
        manifest = super()._get_webmanifest()
        manifest['icons'] = [{'src': ICON % size, 'sizes': '%sx%s' % (size, size), 'type': 'image/png'}
                             for size in (192, 512, 1024)]
        manifest['background_color'] = COLOR
        manifest['theme_color'] = COLOR
        return manifest

    def _icon_path(self):
        return 'steelhouse_task_flow/static/img/app_icon/app_icon_192.png'


class ShAppIcon(http.Controller):

    @http.route(['/apple-touch-icon.png', '/apple-touch-icon-precomposed.png'],
                type='http', auth='public', methods=['GET'], readonly=True)
    def sh_apple_touch_icon(self):
        return http.request.redirect(ICON % 'ios', code=301, local=True)
