from celery_app import celery_app
from parser_app.parsers import parse_data


@celery_app.task(bind=True)
def parse_task(self, url: str, method: str):
    try:
        result = parse_data(url, method)
        return {'status': 'Task completed', 'result': result}
    except Exception as e:
        return {'status': 'Task failed', 'error': str(e)}
