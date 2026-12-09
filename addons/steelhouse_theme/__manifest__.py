{
    'name': 'Steelhouse: ერთი სტილი (ლურჯი)',
    'version': '19.0.1.0.0',
    'category': 'Hidden',
    'summary': 'ერთი სტილი ყველა აპლიკაციაში: ლურჯი ფერები, ერთი შრიფტი (Noto Sans Georgian), ლოგო ზედა ზოლში',
    'description': """
ერთი სტილი ყველა აპლიკაციაში (D-41): Odoo-ს ძირითადი ფერი იისფერის ნაცვლად ლურჯია -
ზედა ზოლი, მთავარი ღილაკები, ბმულები, მონიშვნები. გვერდის ფონი ღია ცისფერ-ნაცრისფერია,
ჩამოსაშლელი სიები და მენიუები მომრგვალებული ბარათია.
მხოლოდ სტილი (SCSS): მოდელი, მონაცემი, JS და უფლებები არ არის. გასათიშად - მოდულის წაშლა (Uninstall).
""",
    'author': 'ფოლადის სახლი',
    'license': 'LGPL-3',
    'depends': ['web'],
    'assets': {
        # the colour variables of Odoo are read first from this file, so every standard screen follows
        'web._assets_primary_variables': [
            ('before', 'web/static/src/scss/primary_variables.scss',
             'steelhouse_theme/static/src/scss/primary_variables.scss'),
        ],
        'web.assets_backend': [
            'steelhouse_theme/static/src/fonts/*',
            'steelhouse_theme/static/src/theme/*',
        ],
        'web.assets_frontend': [
            'steelhouse_theme/static/src/fonts/*',
        ],
    },
    'installable': True,
    'application': False,
}
