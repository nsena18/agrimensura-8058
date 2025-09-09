from ..models import DocumentosEncomiendas
import uuid, hashlib

def ExistsDocumentosEncomiendas(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return DocumentosEncomiendas.objects.filter(id=id).exists()

def hash_key(key):
    # uuid is used to generate a random number
    salt = str(uuid.uuid4().hex)
    key = str(key)
    return hashlib.sha256(salt.encode() + key.encode()).hexdigest() + ':' + salt

def check_key(hashed_key, media_key):
    media_key= str(media_key)
    key, salt = hashed_key.split(':')

    return key == hashlib.sha256(salt.encode() + media_key.encode()).hexdigest()
