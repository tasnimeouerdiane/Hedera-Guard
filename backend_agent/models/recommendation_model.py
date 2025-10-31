
# backend/models/recommendation_model.py
def recommend_rebalance(summary):
    recommendations = []
    for asset, alloc in summary.items():
        if alloc > 50:
            recommendations.append(f"Reduce {asset} to 40%")
        elif alloc < 5:
            recommendations.append(f"Increase {asset} to 10%")
    return recommendations
