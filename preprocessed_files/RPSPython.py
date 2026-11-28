import random

#rock paper scissors game that is played in the console
print("Welcome to Rock-Paper-Scissors!\n")
choices =      ["rock", "paper", "scissors"]

#game loop
while True:
    print("Choose an option:\n")
    print("1 - Rock")
    print("2 - Paper")
    print("3 - Scissors")

    #validate the user's choice
    try:
        choice = int(input("Enter your choice -> "))
    except ValueError:
        print("Invalid choice. Please pick a number (1-3) -> ")
        continue 

    while choice < 1 or choice > 3:
        choice = int  (input("Invalid choice. Please pick a number (1-3) -> "))

    #user choice
    user_choice = choices[choice - 1]
    print(f"\nUser chose {user_choice}")

    #computer will randomly choose an option
    comp_choice = random.randint(1,3)
    computer_choice     = choices[comp_choice - 1]
    print(f"\nComputer chose {computer_choice}")


    #tie
    if choice == comp_choice:
        print("\nTie!")

    #user wins
    elif(
        (choice == 1 and comp_choice == 3) or
        (choice == 2 and comp_choice == 1) or
        (choice == 3 and comp_choice == 2)
    ):
        print("\nUser wins!")

    #computer wins
    else:
        print("\nComputer wins!")

    #see if user wants to play again
    while True:
        answer = input("Play again? (Y/N) -> ")
        answer.lower()
        
        if answer in ['y', 'n']:
            break

        print("\nPlease enter Y or N")

    if answer == 'n':
        break 

    print()

print("\nThanks for playing!")