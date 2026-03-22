from app import db
from models.user_model import User
from models.credit_model import UsageLog

def deduct_credit(user, action, details=None):
    """
    Deducts 1 credit from the user and logs the action.
    Returns True if successful, False if insufficient credits.
    """
    if user.credits > 0:
        user.credits -= 1
        
        log = UsageLog(user_id=user.id, action=action, details=details)
        db.session.add(log)
        db.session.commit()
        return True
    return False

def add_credits(user, amount, action="Admin Top-up", details=None):
    """
    Adds credits to the user and logs the action.
    """
    user.credits += amount
    log = UsageLog(user_id=user.id, action=action, details=details)
    db.session.add(log)
    db.session.commit()
