from managers.cliente_manager import ClienteManager

cases = [
    ('good@example.com', True),
    ('bad-email', False),
    ('', False),
    ('a@b.c', True),
]
print('=== Test validación email ===')
for email, expected in cases:
    res = ClienteManager._is_valid_email(email)
    print(f"{email!r}: {res} (expected {expected})")

print('\n=== Test validación teléfono ===')
phones = [
    ('+34 600-123-456', True),
    ('600123456', True),
    ('(555) 123 4567', True),
    ('abc123', False),
    ('', True),
]
for tel, expected in phones:
    res = ClienteManager._is_valid_telefono(tel)
    print(f"{tel!r}: {res} (expected {expected})")
