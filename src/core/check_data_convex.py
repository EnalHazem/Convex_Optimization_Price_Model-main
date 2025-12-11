import numpy as np
from scipy.spatial import ConvexHull


class DatasetConvexityChecker:
    CONCAVITY_TOLERANCE = 0.80
    CONVEXITY_TOLERANCE = 0.80

    def __init__(self, prices, demands):
        self.prices = np.array(prices)
        self.demands = np.array(demands)

    def check_curvature(self):
    #step 2 check
        revenue = self.prices * self.demands
        idx = np.argsort(self.prices)
        p = self.prices[idx]
        r = revenue[idx]

        dx = np.diff(p)
        dy = np.diff(r)

        non_zero_dx_mask = dx != 0
        if not np.any(non_zero_dx_mask):
            return {"curvature": "Insufficient data"}

        slopes = dy[non_zero_dx_mask] / dx[non_zero_dx_mask]
        curvature = np.diff(slopes)

        if np.all(curvature <= 0):
            return {"curvature": "Concave (Perfect Hill Shape)"}
        elif np.all(curvature >= 0):
            return {"curvature": "Convex (Perfect Bowl Shape)"}
        else:
            return {"curvature": "Non-Convex (Mixed/Bumpy)"}

    def check_convex_hull(self):

        revenue = self.prices * self.demands

        #  Stack Price and Revenue into (x, y) coordinates
        points = np.column_stack((self.prices, revenue))

        #  Compute Convex Hull

        try:
            hull = ConvexHull(points)
        except Exception as e:
            return {"status": "Failed", "reason": str(e), "hull_points": None}


        total_points = len(points)
        hull_points_count = len(hull.vertices)
        ratio = hull_points_count / total_points

        is_perfect_boundary = (hull_points_count == total_points)

        result_text = (
            f"Hull Ratio: {ratio:.1%} ({hull_points_count}/{total_points} points on boundary). "
            f"{'Perfect Geometric Structure.' if is_perfect_boundary else 'Some points are inside the hull (Noise/Non-Convex).'}"
        )

        return {
            "status": "Success",
            "ratio": ratio,
            "message": result_text,
            "hull_indices": hull.vertices,
            "points": points
        }