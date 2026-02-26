from abc import ABC, abstractmethod
from typing import Dict

class LLMClient(ABC):
    @abstractmethod
    def invoke(self, *, system: str, user: str) -> Dict:
        """
        Ejecuta un prompt y retorna SOLO el objeto estructurado.
        Debe lanzar excepción si el output no cumple formato.
        """
        pass