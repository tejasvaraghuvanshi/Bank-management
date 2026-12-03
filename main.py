import json
import random 
import string

from altair import Data

class Bank:
    database = "data.json"
    data = []
    
    try: 
        with open("data.json","r") as fs:
            data = json.loads(fs.read()) #loads() use hota json se data nikalne ke liye

    except Exception as err:
        print(f"An error occured as {err}")

    @classmethod
    def __update(cls):
        with open("data.json", "w") as fs:
            fs.write(json.dumps(Bank.data)) # dumps() use hota hai json me data dump karne ke liye

    def __generate_accountno():
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()",k=2)
        id = digits + alpha + special
        random.shuffle(id)
        return "".join(id)

    def CreateAccount(self):
        info = {
            "name" : input("Enter your name: "),
            "age"  : int(input("Enter your age: ")),
            "contact" : int(input("Enter your contact: ")),
            "email" : input("Enter your email ID: "),
            "pin" : int(input("Enter your Pin: ")),
            "accountNo." : Bank.__generate_accountno(),
            "balance" : 0
        } 
        if info["age"] < 18 or len(str(info["pin"])) != 4:
            print("Bank account cannot be created...")

        else:
            print("Bank Account Created Sucessfully...")
            for key , value in info.items():
                print(f"{key} : {value}")
            Bank.data.append(info)
            Bank.__update()


    def DepositMoney(self):
        accountno = input("Enter your account number:")
        pin = int(input("Enter your pin :"))
    
        user = [i for i in Bank.data if i["accountNo."]==accountno and i["pin"] == pin]
    
        if user == False:
            print("User does not exists..")
    
        else:
            amount = int(input("Enter amount to deposit:"))
            if amount > 10000 and amount < 0:
                print("Sorry the amount is too much to deposit")
    
            else:
                user[0]["balance"] += amount
                Bank.__update()
                print("Amount deposited successfully...")

    def WithdrawMoney(self):
        accountno = input("Enter your account number:")
        pin = int(input("Enter your pin :"))
            
        user = [i for i in Bank.data if i["accountNo."]==accountno and i["pin"] == pin]
            
        if user == False:
            print("User does not exists..")
            
        else:
            amount = int(input("Enter amount to deposit:"))
            if amount > 10000 and amount < 0:
                print("Sorry the amount is too much to Withdraw")
            
            else:
                user[0]["balance"] -= amount
                Bank.__update()
                print("Amount withdrawn successfully...")

    def ShowDetails(self):
        accountno = input("Enter your account number:")
        pin = int(input("Enter your pin:"))

        user = []

        for i in Bank.data:

            if i["accountNo."] == accountno and i["pin"] == pin:
                user.append(i)

            else:
                print("Account does not exist...")

        for key,value in user[0].items():
            print(f"{key} :{value}")

        
    def DeleteUser(self):
        accountno = input("Enter your account number:")
        pin = int(input("Enter your PIN:"))

        user = []
        
        for i in Bank.data:
    
            if i["accountNo."] == accountno and i["pin"] == pin:
                user.append(i)
        
        for key,value in user[0].items():
            print(f"{key} :{value}")
        
        if user == False:
            print("Account does not exist...")

        else:
                check = input("Do you really want to delete your account (Y/N):")
                if check == "N" or check == "n":
                    print("Bypassed")

                else:
                    Bank.data.remove(user[0])
                    print("user deleted successfully")
                    Bank.__update()


    def UpdateUser(self):

        accountno = input("Enter your account number:")
        pin = int(input("Enter your PIN:"))
        
        user = []
                
        for i in Bank.data:
            if i["accountNo."] == accountno and i["pin"] == pin:
                user.append(i)
                
        if user == False:
            print("Account does not exist...")

        else:
            print("You cannot change your account number and balance")
            print("Fill the details for change or leave it empty if no change.")

            new_info = {
                "name" : input("Enter you new name:"),
                "age" : input("Enter your age:"),
                "email" : input("Enter your updated email:"),
                "pin" : input("Enter your new pin: "),
                "contact" : input("Enter your new number:")
            }

            if new_info["name"] == "":
                new_info["name"] = user[0]["name"]
            if new_info["age"] =="":
                new_info["age"] = user[0]["age"]
            if new_info["email"]=="":
                new_info["email"]= user[0]["email"]
            if new_info["pin"]=="":
                new_info["pin"] = user[0]["pin"]
            if new_info["contact"]=="":
                new_info["contact"]= user[0]["contact"]

            new_info["accountNo."] = user[0]["accountNo."]
            new_info["balance"] = user[0]["balance"]

            if type(new_info["age"])==str:
                new_info["age"] = int(new_info["age"])
            if type(new_info["pin"]) == str:
                new_info["pin"] = int(new_info["pin"])
            if type(new_info["contact"]) ==str:
                new_info["contact"] = int(new_info["contact"])

            for i in new_info:
                if new_info[i] == user[0][i]:
                    continue
                else:
                    user[0][i]=new_info[i]

            Bank.__update()
            print("Details updated successfully...")

        
print("Press 1 for Creating account")
print("Press 2 for Depositing money")
print("Press 3 for withdrawing money")
print("Press 4 for Show Details")
print("Press 5 for Updating records")
print("Press 6 for Deleting account ")


user = Bank()

choice = int(input("Enter your choice: "))
if choice == 1:
    user.CreateAccount()
    print(user.data)


if choice == 2:
    user.DepositMoney()

if choice == 3:
    user.WithdrawMoney()

if choice == 4:
    user.ShowDetails()

if choice == 5:
    user.UpdateUser()

if choice == 6:
    user.DeleteUser()
