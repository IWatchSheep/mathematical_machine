"""Standalone demonstration of PROJECT-01.

Run from the repository root:  python -m project01_ordered_units.demo
"""

from project01_ordered_units import (
    SegmentedChain,
    all_cut_sets,
    count_equal_partitions,
    count_partitions,
    cuts_to_composition,
    equal_partitions,
)


def main():
    print("PROJECT-01 demonstration: ordered units and partitions\n")

    chain = SegmentedChain(6, {2, 4})
    print(f"N = {chain.n}, K = {set(chain.cuts)}  ->  C = {chain.composition}")
    print(f"  equal partition: {chain.is_equal()}, block length {chain.block_length()}")
    back = SegmentedChain.from_composition(chain.composition)
    print(f"  composition back to cuts: K = {set(back.cuts)}  (round trip ok: {back == chain})\n")

    print("All partitions of N = 4 (cut set -> composition, equal?):")
    for k in all_cut_sets(4):
        c = cuts_to_composition(4, k)
        print(f"  {str(set(k)) if k else '{}':>12} -> {c}  {'equal' if len(set(c)) == 1 else ''}")
    print()

    print(" N  partitions 2^(N-1)  equal partitions tau(N)  block lengths")
    for n in range(1, 9):
        lengths = [p.block_length() for p in equal_partitions(n)]
        print(f"{n:2}  {count_partitions(n):18}  {count_equal_partitions(n):23}  {lengths}")
    print()

    k6_2, k6_3 = SegmentedChain(6, (2, 4)), SegmentedChain(6, (3,))
    print("Refinement on N = 6 (more cuts = finer):")
    print(f"  (2,2,2) refines (3,3)? {k6_2.refines(k6_3)}")
    print(f"  join (coarsest common refinement): {k6_2.join(k6_3).composition}")
    print(f"  meet (finest common coarsening):   {k6_2.meet(k6_3).composition}")


if __name__ == "__main__":
    main()
