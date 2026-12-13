from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    @staticmethod
    def get_magazzini():
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                query = "SELECT * FROM magazzino"
                cursor.execute(query)
                result = []
                for row in cursor:
                    magazzino = Magazzino(**row)
                    result.append(magazzino)
                return result
            finally:
                cursor.close()
        finally:
            conn.close()



    @staticmethod
    def get_id_nodi(year):
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                query = """SELECT id_magazzino1 AS id1, id_magazzino2 AS id2 
                           FROM rotta 
                           WHERE anno <= %s """
                cursor.execute(query, (year,))
                result = set() # Set per non avere doppioni
                for row in cursor:
                    id1 = row["id1"]
                    id2 = row["id2"]
                    result.add(id1)
                    result.add(id2)
                return list(result) # Restituisco convertendo a lista
            finally:
                cursor.close()
        finally:
            conn.close()

    @staticmethod
    def get_rotte(year):
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                query = "SELECT * FROM rotta WHERE anno <= %s"
                cursor.execute(query, (year, ))
                result = []
                for row in cursor:
                    rotta = Rotta(row["id"], row["id_magazzino1"], row["id_magazzino2"], float(row["distanza"]), row["tipo_strada"], row["durata"], row["anno"])
                    result.append(rotta)
                return result
            finally:
                cursor.close()
        finally:
            conn.close()