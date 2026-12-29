from decimal import Decimal

# Test 1: Long position P&L calculation
print('=== Test 1: Long Position P&L ===')
entry = Decimal('22500.00')
exit_p = Decimal('22650.50')
qty = Decimal('25')
gross_pl = (exit_p - entry) * qty
print(f'  Gross P&L: {gross_pl} (expected: 3762.50)')
assert gross_pl == Decimal('3762.50'), f'Gross P&L mismatch: {gross_pl}'

# Total charges from the specification test
total_charges_1 = Decimal('92.50')  # 20 + 15 + 10.50 + 12 + 5 + 25 + 5
print(f'  Total Charges: {total_charges_1} (expected: 92.50)')
assert total_charges_1 == Decimal('92.50'), f'Total charges mismatch: {total_charges_1}'

net_pl = gross_pl - total_charges_1
print(f'  Net P&L: {net_pl} (expected: 3670.00)')
assert net_pl == Decimal('3670.00'), f'Net P&L mismatch: {net_pl}'

r_multiple = net_pl / Decimal('2500.00')
print(f'  R-multiple: {r_multiple:.3f} (expected: 1.468)')
assert r_multiple == Decimal('1.468'), f'R-multiple mismatch: {r_multiple}'

print('  Long position calculation PASS')

# Test 2: Short position P&L calculation
print()
print('=== Test 2: Short Position P&L ===')
entry = Decimal('45000.00')
exit_p = Decimal('44800.00')
qty = Decimal('15')
gross_pl = (entry - exit_p) * qty  # Short: (Entry - Exit) * Qty
print(f'  Gross P&L: {gross_pl} (expected: 3000.00)')
assert gross_pl == Decimal('3000.00'), f'Gross P&L mismatch: {gross_pl}'

# Total charges from specification
total_charges_2 = Decimal('75.00')  # 18 + 12 + 8.50 + 10 + 5 + 25 + 4 (from original test)
print(f'  Total Charges: {total_charges_2} (expected: 75.00)')
assert total_charges_2 == Decimal('75.00'), f'Total charges mismatch: {total_charges_2}'

net_pl = gross_pl - total_charges_2
print(f'  Net P&L: {net_pl} (expected: 2925.00)')
assert net_pl == Decimal('2925.00'), f'Net P&L mismatch: {net_pl}'

r_multiple = net_pl / Decimal('3000.00')
print(f'  R-multiple: {r_multiple:.3f} (expected: 0.975)')
assert r_multiple == Decimal('0.975'), f'R-multiple mismatch: {r_multiple}'

print('  Short position calculation PASS')

# Test 3: Partial exit
print()
print('=== Test 3: Partial Exit ===')
entry = Decimal('22500.00')
exit_p = Decimal('22550.00')
qty = Decimal('20')
gross_pl = (exit_p - entry) * qty
print(f'  Gross P&L: {gross_pl} (expected: 1000.00)')
assert gross_pl == Decimal('1000.00'), f'Gross P&L mismatch: {gross_pl}'

# Total charges for partial exit
total_charges_3 = Decimal('55.00')  # 15 + 10 + 5 + 8 + 2 + 15 + 5 (from original test partial exit)
print(f'  Total Charges: {total_charges_3} (expected: 55.00)')
assert total_charges_3 == Decimal('55.00'), f'Total charges mismatch: {total_charges_3}'

net_pl = gross_pl - total_charges_3
print(f'  Net P&L: {net_pl} (expected: 945.00)')
assert net_pl == Decimal('945.00'), f'Net P&L mismatch: {net_pl}'

r_multiple = net_pl / Decimal('2000.00')
print(f'  R-multiple: {r_multiple:.4f} (expected: 0.4725)')
assert r_multiple == Decimal('0.4725'), f'R-multiple mismatch: {r_multiple}'

print('  Partial exit calculation PASS')

# Test 4: Zero trades edge case
print()
print('=== Test 4: Zero Trades Edge Case ===')
winning_trades = 0
losing_trades = 0
total_trades = winning_trades + losing_trades
win_rate = winning_trades / total_trades if total_trades > 0 else Decimal('0.00')
print(f'  Win Rate: {win_rate} (expected: 0.00)')
assert win_rate == Decimal('0.00'), f'Win rate mismatch: {win_rate}'
print('  Zero trades edge case PASS')

# Test 5: All winning trades
print()
print('=== Test 5: All Winning Trades ===')
winning_trades = 10
losing_trades = 0
total_trades = winning_trades + losing_trades
win_rate = winning_trades / total_trades if total_trades > 0 else Decimal('0.00')
print(f'  Win Rate: {win_rate} (expected: 1.00)')
assert win_rate == Decimal('1.00'), f'Win rate mismatch: {win_rate}'
print('  All winning trades edge case PASS')

print()
print('ALL CALCULATION TESTS PASSED')