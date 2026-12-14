from model.model import Model

model = Model()
model.build_weighted_graph(2000)
model.get_edges_weight_min_max()