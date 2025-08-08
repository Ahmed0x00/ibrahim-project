from datetime import datetime, timedelta

def calculate_installment_plan(total_price, down_payment, months):
    principal = total_price - down_payment
    total_interest = principal * 0.02 * months
    total_with_interest = round(principal + total_interest, 2)
    base_installment = round(total_with_interest / months, 2)
    installments = [base_installment] * months
    sum_installments = round(sum(installments), 2)
    diff = total_with_interest - sum_installments
    installments[-1] = round(installments[-1] + diff, 2)
    plan = []
    remaining = total_with_interest
    first_date = datetime.today().strftime('%Y-%m-%d')
    for i in range(1, months + 1):
        due_date = (datetime.strptime(first_date, '%Y-%m-%d') + timedelta(days=30*(i-1))).strftime('%Y-%m-%d')
        inst_amt = installments[i-1]
        next_remaining = max(0, round(remaining - inst_amt, 2))
        plan.append({
            'number': i,
            'due_date': due_date,
            'amount': inst_amt,
            'remaining': next_remaining
        })
        remaining = next_remaining
    return plan, round(sum(installments) + down_payment, 2)
