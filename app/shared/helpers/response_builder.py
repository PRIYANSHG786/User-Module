from fastapi.responses import JSONResponse

def build_response(data=None, message="Success", status_code=200):
    return JSONResponse(status_code=status_code, content={
        "status": "success",
        "message": message,
        "data": data
    })
