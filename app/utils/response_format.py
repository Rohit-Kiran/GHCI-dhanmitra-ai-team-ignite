"""
Response Formatting Utilities
Provides consistent API response structures
"""

from flask import jsonify


def success_response(data=None, message="Success", status_code=200):
    """
    Format successful API response
    
    Args:
        data: Response data (dict, list, or None)
        message: Success message
        status_code: HTTP status code (default: 200)
        
    Returns:
        Flask JSON response
    """
    response = {
        'success': True,
        'message': message,
        'data': data
    }
    return jsonify(response), status_code


def error_response(message="An error occurred", errors=None, status_code=400):
    """
    Format error API response
    
    Args:
        message: Error message
        errors: Additional error details (dict or list)
        status_code: HTTP status code (default: 400)
        
    Returns:
        Flask JSON response
    """
    response = {
        'success': False,
        'message': message,
        'errors': errors
    }
    return jsonify(response), status_code


def validation_error_response(errors, message="Validation failed"):
    """
    Format validation error response
    
    Args:
        errors: Dictionary of field-level errors
        message: General error message
        
    Returns:
        Flask JSON response with 400 status
    """
    return error_response(message=message, errors=errors, status_code=400)


def not_found_response(resource="Resource", resource_id=None):
    """
    Format 404 not found response
    
    Args:
        resource: Name of the resource (e.g., "Transaction", "User")
        resource_id: ID of the missing resource
        
    Returns:
        Flask JSON response with 404 status
    """
    message = f"{resource} not found"
    if resource_id:
        message += f" (ID: {resource_id})"
    
    return error_response(message=message, status_code=404)


def unauthorized_response(message="Unauthorized access"):
    """
    Format 401 unauthorized response
    
    Args:
        message: Unauthorized message
        
    Returns:
        Flask JSON response with 401 status
    """
    return error_response(message=message, status_code=401)


def forbidden_response(message="Forbidden access"):
    """
    Format 403 forbidden response
    
    Args:
        message: Forbidden message
        
    Returns:
        Flask JSON response with 403 status
    """
    return error_response(message=message, status_code=403)


def server_error_response(message="Internal server error", error_details=None):
    """
    Format 500 server error response
    
    Args:
        message: Error message
        error_details: Additional error information (optional)
        
    Returns:
        Flask JSON response with 500 status
    """
    return error_response(message=message, errors=error_details, status_code=500)
