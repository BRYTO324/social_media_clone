from django import template

register = template.Library()

@register.filter
def unread_count(thread, user):
    return thread.messages.filter(is_read=False).exclude(sender=user).count()