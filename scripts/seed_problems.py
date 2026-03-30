"""Seed the database with curated frontier mathematics problems."""
import asyncio
import uuid
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from sqlalchemy import select
from app.database import async_session
from app.models.user import User, UserRole
from app.models.problem import Problem

SEED_PROBLEMS = [
    {
        "title": "Collatz Conjecture: Characterizing Divergent Trajectories",
        "domain": "Number Theory",
        "difficulty_label": "Open",
        "statement": (
            "The Collatz conjecture states that for any positive integer $n$, the sequence "
            "defined by $f(n) = n/2$ if $n$ is even, and $f(n) = 3n+1$ if $n$ is odd, "
            "eventually reaches 1.\n\n"
            "**Problem**: Can we characterize the algebraic structure of hypothetical "
            "divergent trajectories? Specifically, if a counterexample exists, what "
            "constraints must its trajectory satisfy modulo small primes?\n\n"
            "**Sub-problems**:\n"
            "1. Analyze the density of stopping times for integers in $[1, N]$ as $N \\to \\infty$\n"
            "2. Investigate connections between Collatz dynamics and $p$-adic analysis\n"
            "3. Explore computational bounds: verify for all $n < 10^{20}$"
        ),
    },
    {
        "title": "Goldbach's Conjecture: Representation Density",
        "domain": "Number Theory",
        "difficulty_label": "Open",
        "statement": (
            "Goldbach's conjecture asserts that every even integer $n > 2$ can be written as "
            "the sum of two primes.\n\n"
            "**Problem**: Study the Goldbach representation function "
            "$r(n) = |\\{(p,q) : p+q = n, \\; p,q \\text{ prime}\\}|$.\n\n"
            "**Sub-problems**:\n"
            "1. Prove lower bounds on $r(n)$ for sufficiently large $n$ (Hardy-Littlewood prediction: "
            "$r(n) \\sim 2C_2 \\frac{n}{(\\ln n)^2} \\prod_{p|n, p>2} \\frac{p-1}{p-2}$)\n"
            "2. Investigate the variance of $r(n)$ over intervals $[N, N+H]$\n"
            "3. Connect to sieve methods and the parity barrier"
        ),
    },
    {
        "title": "Twin Prime Gaps: Bounded Gaps Between Primes",
        "domain": "Number Theory",
        "difficulty_label": "Frontier",
        "statement": (
            "Following Zhang's breakthrough and the Polymath 8 project, we know there are "
            "infinitely many pairs of primes with gap at most 246.\n\n"
            "**Problem**: Can we further reduce the bound on $\\liminf_{n\\to\\infty}(p_{n+1} - p_n)$?\n\n"
            "**Sub-problems**:\n"
            "1. Optimize the Maynard-Tao sieve weights for the GPY framework\n"
            "2. Investigate the role of the Elliott-Halberstam conjecture in reducing the gap to 6\n"
            "3. Explore connections to the distribution of primes in arithmetic progressions\n"
            "4. Computational: find explicit admissible tuples of minimal diameter"
        ),
    },
    {
        "title": "The Hadwiger-Nelson Problem in Higher Dimensions",
        "domain": "Combinatorics",
        "difficulty_label": "Open",
        "statement": (
            "The chromatic number of the plane $\\chi(\\mathbb{R}^2)$ satisfies "
            "$5 \\leq \\chi(\\mathbb{R}^2) \\leq 7$ (de Grey's 2018 lower bound).\n\n"
            "**Problem**: Determine $\\chi(\\mathbb{R}^d)$ for small dimensions $d$.\n\n"
            "**Sub-problems**:\n"
            "1. Can the lower bound $\\chi(\\mathbb{R}^2) \\geq 5$ be improved using "
            "smaller unit-distance graphs?\n"
            "2. What is $\\chi(\\mathbb{R}^3)$? Current bounds: $6 \\leq \\chi(\\mathbb{R}^3) \\leq 15$\n"
            "3. Investigate fractional chromatic numbers of unit-distance graphs\n"
            "4. Explore connections to the Borsuk conjecture"
        ),
    },
    {
        "title": "Cap Set Problem and Polynomial Method Extensions",
        "domain": "Combinatorics",
        "difficulty_label": "Active",
        "statement": (
            "Croot-Lev-Pach and Ellenberg-Gijswijt proved that cap sets in $\\mathbb{F}_3^n$ "
            "have size at most $O(2.756^n)$, resolving the cap set conjecture.\n\n"
            "**Problem**: Extend the polynomial method to related problems.\n\n"
            "**Sub-problems**:\n"
            "1. Can the slice rank method improve bounds for the sunflower conjecture?\n"
            "2. Apply the method to progression-free sets in $\\mathbb{Z}_N$\n"
            "3. Investigate tri-colored sum-free sets and their connections to matrix multiplication\n"
            "4. Explore limitations of the polynomial method via barrier results"
        ),
    },
    {
        "title": "Navier-Stokes Regularity: Partial Results",
        "domain": "Analysis",
        "difficulty_label": "Millennium",
        "statement": (
            "The Navier-Stokes existence and smoothness problem asks whether smooth, "
            "globally defined solutions exist for the 3D incompressible Navier-Stokes equations:\n\n"
            "$$\\frac{\\partial \\mathbf{u}}{\\partial t} + (\\mathbf{u} \\cdot \\nabla)\\mathbf{u} "
            "= -\\nabla p + \\nu \\Delta \\mathbf{u} + \\mathbf{f}$$\n\n"
            "**Problem**: Investigate partial regularity results and potential singularity formation.\n\n"
            "**Sub-problems**:\n"
            "1. Improve the Caffarelli-Kohn-Nirenberg partial regularity theorem\n"
            "2. Study Type I blow-up scenarios and their geometric structure\n"
            "3. Investigate the role of vortex stretching in potential singularity formation\n"
            "4. Explore connections to the Euler equations and inviscid limits"
        ),
    },
    {
        "title": "The Kakeya Conjecture over Finite Fields and R^n",
        "domain": "Analysis",
        "difficulty_label": "Open",
        "statement": (
            "A Kakeya set in $\\mathbb{R}^n$ contains a unit line segment in every direction. "
            "The Kakeya conjecture states that Kakeya sets in $\\mathbb{R}^n$ must have "
            "Hausdorff dimension $n$.\n\n"
            "**Problem**: Bridge the gap between finite field results (where the conjecture is "
            "proved) and the Euclidean setting.\n\n"
            "**Sub-problems**:\n"
            "1. Improve the Katz-Tao bound $\\dim \\geq (2n+2)/3 + \\epsilon_n$\n"
            "2. Investigate the polynomial partitioning approach of Guth\n"
            "3. Connect to restriction estimates and Bochner-Riesz conjecture\n"
            "4. Study the relationship between Kakeya and Nikodym sets"
        ),
    },
    {
        "title": "Invariant Subspace Problem for Hilbert Spaces",
        "domain": "Functional Analysis",
        "difficulty_label": "Open",
        "statement": (
            "Does every bounded linear operator $T: H \\to H$ on a separable, "
            "infinite-dimensional Hilbert space $H$ have a non-trivial closed invariant subspace?\n\n"
            "**Problem**: Investigate special classes of operators and structural constraints.\n\n"
            "**Sub-problems**:\n"
            "1. Study the problem for operators close to normal operators\n"
            "2. Investigate the role of the essential spectrum\n"
            "3. Explore connections to the Kadison-Singer problem (now resolved)\n"
            "4. Can techniques from Enflo's Banach space counterexample be adapted?"
        ),
    },
]


async def seed():
    async with async_session() as db:
        # Find or create an admin user for seeding
        result = await db.execute(
            select(User).where(User.role == UserRole.ADMIN).limit(1)
        )
        admin = result.scalar_one_or_none()

        if admin is None:
            admin = User(
                email="admin@polymathai.org",
                display_name="PolyMathAI Admin",
                oauth_provider="system",
                oauth_id="seed-admin",
                role=UserRole.ADMIN,
            )
            db.add(admin)
            await db.flush()
            print(f"Created admin user: {admin.email}")

        # Seed problems
        for problem_data in SEED_PROBLEMS:
            existing = await db.execute(
                select(Problem).where(Problem.title == problem_data["title"])
            )
            if existing.scalar_one_or_none():
                print(f"  Skipping (exists): {problem_data['title'][:60]}")
                continue

            problem = Problem(
                title=problem_data["title"],
                statement=problem_data["statement"],
                domain=problem_data["domain"],
                difficulty_label=problem_data["difficulty_label"],
                created_by=admin.id,
            )
            db.add(problem)
            print(f"  Created: {problem_data['title'][:60]}")

        await db.commit()
        print("\nSeeding complete!")


if __name__ == "__main__":
    asyncio.run(seed())
