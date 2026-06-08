import json


def register_filters(app):
    @app.template_filter('from_json')
    def from_json_filter(s):
        try:
            return json.loads(s)
        except Exception:
            return []

    @app.template_filter('tojson_pretty')
    def tojson_pretty_filter(obj):
        return json.dumps(obj, indent=2)
