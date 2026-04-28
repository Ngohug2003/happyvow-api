import inspect

from utils.custom_log import clog


class CustomException(Exception):
    status_code: int
    message: str = ""
    payload: dict | str | None = None

    def __init__(self, status_code=500, message='Unknown error', payload=None):
        Exception.__init__(self)
        caller_frame_record = inspect.stack()[1]  # 0 represents this line
        frame = caller_frame_record[0]
        info = inspect.getframeinfo(frame)
                
        log_message = str(message).replace('<', '[').replace('>', ']')
        log_payload = str(payload).replace('<', '[').replace('>', ']') if payload is not None else ''
        log_detail = (
            f'{info.filename} >> {info.function} >> {info.lineno}: '
            f'{log_message} - {log_payload}'
        )
        
        if status_code == 500:
            clog.opt(colors=True).critical(f'<r>Errors:</r> {log_detail}')
        else:
            clog.opt(colors=True).error(f'<r>Errors:</r> {log_detail}')
            
        clog.info('======================= END  REQUEST =======================')
        
        self.message = message
        self.status_code = status_code
        self.payload = payload

    @staticmethod
    def validation_error(field: str, message: str, type: str = "value_error", loc: str = "body"):
        location = [loc, field] if loc else [field]
        return [{
            "loc": location,
            "msg": message,
            "type": type
        }]

    def __str__(self):
        return self.message