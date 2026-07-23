#!/usr/bin/env python3
FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]

print("="*70)
print("  FALLOS POR N MOD 3")
print("="*70)

for m in range(3):
    f = [n for n in FALLOS if n % 3 == m]
    print(f"  N≡{m} mod3: {len(f)} fallos → {sorted(f)}")

print("\n" + "="*70)
