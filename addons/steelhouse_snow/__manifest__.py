{
    'name': 'Steelhouse: ფიფქები',
    'version': '19.0.1.1.0',
    'category': 'Hidden',
    'summary': 'ზედა ზოლზე ფიფქები ცვივა - ყველა აპლიკაციაში; შესვლის გვერდის ლოგო დათოვლილია',
    'description': """
ზედა ზოლზე (navbar) ფიფქები ცვივა ყველა აპლიკაციაში (D-38).
შესვლის გვერდზე ლოგოს თოვლი ადევს.
მხოლოდ CSS: მონაცემი, მოდელი და JS არ არის. გასათიშად - მოდულის წაშლა (Uninstall).
""",
    'author': 'ფოლადის სახლი',
    'license': 'LGPL-3',
    'depends': ['web'],
    'assets': {
        'web.assets_backend': [
            'steelhouse_snow/static/src/snow/*',
        ],
        'web.assets_frontend': [
            'steelhouse_snow/static/src/login/*',
        ],
    },
    'installable': True,
    'application': False,
}
