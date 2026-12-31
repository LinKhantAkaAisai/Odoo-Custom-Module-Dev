{
    "name": "Lecturer Training",
    "version": "18.0.1.11.0",
    "depends": ["website_slides", "hr"],
    "data": [
        "security/training_groups.xml",
        "security/ir.model.access.csv",
        "views/slide_views.xml",
        "views/progress_views.xml",
        "views/templates.xml",
        "views/hr_employee_views.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "lecturer_training/static/src/css/locks.css",
            "lecturer_training/static/src/js/locks.js",
        ],
    },
    "application": True,
    "license": "LGPL-3",
}
