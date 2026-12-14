import copy

import networkx as nx
from database.dao import DAO
from networkx.exception import NetworkXNoPath
from itertools import combinations


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self._lista_magazzini = []
        self._dizionario_magazzini = {}

        self.popola_magazzini()

        self._nodi = []
        self._rotte = None
        self.G = nx.Graph()


    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G.clear() # Prima pulisco il grafo
        self._nodi = []

        # Metto i nodi
        id_nodi = DAO.get_id_nodi(year)

        for magazzino in self._lista_magazzini:
            if magazzino.id in id_nodi:
                self._nodi.append(magazzino)

        self.G.add_nodes_from(self._nodi)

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

            self.G.add_edge(u, v, weight=weight)



    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        pesi = []
        for u in self.G.nodes():
            for v in self.G.nodes():
                if u != v and self.G.has_edge(u, v):    # Devo anche controllare che l'arco tra u e v esista
                    pesi.append(self.G[u][v]["weight"])

        if len(pesi) == 0:
            return None, None
        return min(pesi), max(pesi)



    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        pesi = []
        cont_pesi_maggiori = 0
        cont_pesi_minori = 0
        for u in self.G.nodes():
            for v in self.G.nodes():
                if u < v and self.G.has_edge(u, v):  # Devo anche controllare che l'arco tra u e v esista
                    pesi.append(self.G[u][v]["weight"])

        for peso in pesi:
            if peso < soglia:
                cont_pesi_minori += 1
            elif peso > soglia:
                cont_pesi_maggiori += 1

        return cont_pesi_minori, cont_pesi_maggiori


    def popola_magazzini(self):
        if len(self._lista_magazzini) == 0:
            self._lista_magazzini = DAO.get_magazzini()

        for magazzino in self._lista_magazzini:
            self._dizionario_magazzini[magazzino.id] = magazzino


    """Implementare la parte di ricerca del cammino minimo"""

    def calcola_cammino_minimo(self, soglia):

        # Qui memorizzo, ed aggiorno di volta in volta, peso minimo e percorso minimo
        self._peso_minimo = float("inf")
        self._percorso_minimo = []

        for nodo in self.G.nodes(): # Devo farlo per tutti i nodi perché cerco il percorso minimo tra tutti i nodi possibili
            # Soluzione parziale
            parziale = [nodo]

            # Avvio la ricorsione
            self.ricorsione(parziale, soglia)

        return self._peso_minimo, self._percorso_minimo

    def ricorsione(self, parziale, soglia):
        # Se ho finito (ovvero se il cammino ha almeno 2 archi, quindi 3 nodi)
        if len(parziale) >= 3:
            peso_cammino_corrente = self.calcola_peso_cammino(parziale)
            # Se il peso del cammino corrente è minore del minimo trovato finora, aggiorno
            if peso_cammino_corrente < self._peso_minimo:
                self._peso_minimo = peso_cammino_corrente
                self._percorso_minimo = copy.deepcopy(parziale)
            return  # Ritorno perché aggiungere archi aumenterebbe solo il peso del cammino

        # Altrimenti, se non ho finito ricorro
        for vicino in self.G.neighbors(parziale[-1]):
            peso_arco = self.G[parziale[-1]][vicino]["weight"]
            if vicino not in parziale and peso_arco > soglia:   # Se il vicino non è già stato visitato e se il suo peso supera la soglia, lo aggiungo
                parziale.append(vicino)
                self.ricorsione(parziale, soglia)
                parziale.pop()

    # Funzione per calcolare il peso del cammino (della soluzione) una volta trovata
    def calcola_peso_cammino(self, cammino):
        peso = 0
        for i in range(len(cammino) - 1):
            a = cammino[i]
            b = cammino[i + 1]
            peso += self.G[a][b]["weight"]

        return peso


    def calcola_cammino_minimo_networkx(self, soglia):
        # Filtro il grafo, contiene tutti i nodi, ma solo gli archi
        # con peso maggiore della soglia (self.G non viene modificato)
        H = nx.subgraph_view(self.G,filter_edge=lambda u, v: self.G[u][v]["weight"] > soglia)

        peso_min = float("inf")
        percorso_min = []

        # Provo tutte le coppie di nodi, ciascuna una sola volta
        for source, target in combinations(H.nodes(), 2):
            # Se i due nodi non sono collegati, passo alla coppia successiva
            if not nx.has_path(H, source, target):
                continue

            # Genera i cammini senza cicli tra i due nodi, dal più leggero al più pesante
            for percorso in nx.shortest_simple_paths(H, source, target, weight="weight"):
                # Almeno 3 nodi, almeno 2 archi
                if len(percorso) >= 3:
                    # Somma dei pesi degli archi del cammino
                    peso = self.calcola_peso_cammino(percorso)

                    # Se è migliore del minimo, aggiorno la soluzione
                    if peso < peso_min:
                        peso_min = peso
                        percorso_min = percorso

                    # Il primo cammino valido è il migliore per questa coppia
                    break

        return peso_min, percorso_min