from dataclasses import dataclass
from datetime import datetime

@dataclass
class Rotta:
    id : int
    id_magazzino1 : int
    id_magazzino2 : int
    distanza : float
    tipo_strada : str
    durata : datetime
    anno : int

