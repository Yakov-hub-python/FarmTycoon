from logic.vip import add_vip_days
from logic.time import now
from models import User

def get_referral_link(user_id: str, bot_username: str = 'FarmTycoonGameBot'):
    return f'https://t.me/{bot_username}?start=ref_{user_id}'

def process_referral(new_user: User, inviter: User, inviter_reward: int = 5000, new_user_reward: int = 1500):
    if new_user.id == inviter.id: return { 'ok': False, 'error': 'self_referral' }
    if new_user.referred_by: return { 'ok': False, 'error': 'already_referred' }
    if now() - new_user.created_at > 60: return { 'ok': False, 'error': 'invalid_timing' }
    
    new_user.referred_by = inviter.id
    inviter.coin += inviter_reward
    inviter.referral_count += 1
    if inviter.referral_count % 3 == 0:
        add_vip_days(inviter, 7, 'referral_bonus')
    
    new_user.coin += new_user_reward
    return { 'ok': True, 'inviter_reward': inviter_reward, 'new_user_reward': new_user_reward }