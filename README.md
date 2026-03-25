A FASTAPI + GEMINI Module

Things it handle:

* Create Template with placeholders
* Versioning the templates
* Call the gemini API with selected version and User provided data
* Compare the different version with response, token, speed/latency


### Structure
```
m2/
├── main.py
├── .env
├── routers/
│   └── prompts.py
├── services/
│   ├── gemini.py        ← your Gemini wrapper
│   └── template_engine.py  ← your fill_template + extras
├── schemas/
│   └── prompt_models.py ← Pydantic schemas
└── db/
    └── database.py      ← SQLAlchemy + tables
```