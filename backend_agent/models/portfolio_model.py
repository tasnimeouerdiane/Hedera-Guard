# backend/models/portfolio_model.py
class Portfolio:
    def __init__(self, name, owner, assets):
        self.name = name
        self.owner = owner
        self.assets = assets  # dict {Asset: Allocation}
