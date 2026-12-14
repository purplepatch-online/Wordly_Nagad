from channels.routing import ProtocolTypeRouter
from django.core.asgi import get_asgi_application

# Wordly has no WebSocket endpoints (the live-quiz sockets belonged to Quizard's apps.quizes).
application = ProtocolTypeRouter({
    "http": get_asgi_application(),
})
