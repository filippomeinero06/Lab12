import networkx as nx
from database.dao import DAO


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self._lista_magazzini = []
        self._dizionario_magazzini = {}

        self.popola_magazzini()

        self._nodi = []
        self._rotte = None
        self._grafo = nx.Graph()


    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self._grafo.clear() # Prima pulisco il grafo

        # Metto i nodi
        id_nodi = DAO.get_id_nodi(year)

        for magazzino in self._lista_magazzini:
            if magazzino.id in id_nodi:
                self._nodi.append(magazzino)

        self._grafo.add_nodes_from(self._nodi)

        self._rotte = DAO.get_rotte(year)

        for rotta in self._rotte:
            u = self._dizionario_magazzini[rotta.id_magazzino1]
            v = self._dizionario_magazzini[rotta.id_magazzino2]
            if rotta.tipo_strada == "autostrada":
                weight = rotta.distanza
            elif rotta.tipo_strada == "statale":
                weight = rotta.distanza * 1.5
            else:
                weight = rotta.distanza * 2

            self._grafo.add_edge(u, v, weight=weight)



    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO

    def popola_magazzini(self):
        if len(self._lista_magazzini) == 0:
            self._lista_magazzini = DAO.get_magazzini()

        for magazzino in self._lista_magazzini:
            self._dizionario_magazzini[magazzino.id] = magazzino