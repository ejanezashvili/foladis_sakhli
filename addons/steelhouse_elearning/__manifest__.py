{
    'name': 'Steelhouse: სასწავლო კურსები',
    'version': '19.0.1.27.0',
    'summary': 'კურსებზე მოწვევა დეპარტამენტებით, მასალის გამოქვეყნება დროზე, კურსის ვადა შეხსენებით',
    'description': """
სტანდარტული eLearning-ის (website_slides) დამატებები (D-33):
- მოწვევის ფანჯარა: ყველა თანამშრომელი / დეპარტამენტები / თანამშრომლები, შეტყობინება თანამშრომლის პარამეტრით;
- კურსის მასალების სიაში გამოქვეყნების ჩამრთველი, მასალის „გამოქვეყნების დრო“;
- კურსის „ბოლო ვადა“ და შეხსენება მათთვის, ვისაც კურსი არ დაუსრულებია.
""",
    'author': 'ფოლადის სახლი',
    'license': 'LGPL-3',
    'depends': ['website_slides', 'hr', 'mass_mailing_slides'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_cron_data.xml',
        'views/slide_channel_views.xml',
        'views/website_slides_templates.xml',
        'views/website_theme_templates.xml',
        'views/backend_theme_views.xml',
        'wizard/slide_channel_invite_views.xml',
        'wizard/course_message_views.xml',
        'wizard/quiz_import_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'steelhouse_elearning/static/src/backend_theme/elearning_app_class.js',
            'steelhouse_elearning/static/src/backend_theme/backend_theme.scss',
            'steelhouse_elearning/static/src/website_no_edit/website_no_edit.xml',
        ],
        'web.assets_frontend': [
            'steelhouse_elearning/static/src/quiz_feedback/quiz_feedback.js',
            'steelhouse_elearning/static/src/quiz_feedback/quiz_multi.xml',
            'steelhouse_elearning/static/src/website_theme/website_theme.scss',
        ],
        'website_slides.slide_embed_assets': [
            ('after', 'website_slides/static/lib/pdfslidesviewer/PDFSlidesViewer.js',
             'steelhouse_elearning/static/src/pdf_fit_width/pdf_fit_width.js'),
        ],
    },
    'installable': True,
}
