#include <iostream>
#include <fstream>
using namespace std;

int main() {

    int choice;
    string category;
    float amount;

    while(true) {

        cout << "\n1. Add Expense\n";
        cout << "2. View Expenses\n";
        cout << "3. Exit\n";
        cout << "Enter choice: ";
        cin >> choice;

        if(choice == 1) {

            ofstream file("expenses.txt", ios::app);

            cout << "Enter category: ";
            cin >> category;

            cout << "Enter amount: ";
            cin >> amount;

            file << category << " " << amount << endl;

            file.close();

            cout << "Expense saved!\n";
        }

        else if(choice == 2) {

            ifstream file("expenses.txt");

            cout << "\nYour Expenses:\n";

            while(file >> category >> amount) {
                cout << category << " : " << amount << endl;
            }

            file.close();
        }

        else if(choice == 3) {
            break;
        }

        else {
            cout << "Invalid choice\n";
        }
    }

    return 0;
}
