from model.model import Model

model = Model()
model.build_weighted_graph(2000)
print(model._grafo)
