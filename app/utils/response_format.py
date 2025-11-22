
from flask import jsonify

def success_response(data=None, message="Success", status_code=200):
    response = {
        'success': True,
        'message': message,
        'data': data
    }
    return jsonify(response), status_code

def error_response(message="An error occurred", errors=None, status_code=400):
    response = {
        'success': False,
        'message': message,
        'errors': errors
    }
    return jsonify(response), status_code

def validation_error_response(errors, message="Validation failed"):
    return error_response(message=message, errors=errors, status_code=400)

def not_found_response(resource="Resource", resource_id=None):
    message = f"{resource} not found"
    if resource_id:
        message += f" (ID: {resource_id})"
    
    return error_response(message=message, status_code=404)

def unauthorized_response(message="Unauthorized access"):
    return error_response(message=message, status_code=401)

def forbidden_response(message="Forbidden access"):
    return error_response(message=message, status_code=403)

def server_error_response(message="Internal server error", error_details=None):
    return error_response(message=message, errors=error_details, status_code=500)
