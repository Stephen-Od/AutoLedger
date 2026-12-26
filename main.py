expenses = []
def main():
    while True:
        print("\n========================")
        print("      AUTOLEDGER")
        print("========================")
        print("1. Add expense")
        print("2. View expenses")
        print("3. View total spending")
        print("4. Exit")

        choice = input("Select an option: ")
        
        if choice =='1':
            add_expense()
        elif choice == '4':
            print ('Goodbye!')
            break
        else:
            print ('Invalid or unavailable option')
def add_expense():
    category = input('Enter Category: ')
    amount = float (input('Enter amount (€): '))
    description = input('Enter description: ')

    expense = {
        'category': category,
        'amount': amount,
        'description': description
    }

    expenses.append(expense)
    print('Expense added succesfully!')

if __name__ == "__main__":
    main()