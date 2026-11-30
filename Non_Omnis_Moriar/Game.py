import tkinter as tk
from GameManager import GameManager


def main():
    window = tk.Tk(baseName="Non Omnis Moria: Ruins of Mora")
    window.title("Non Omnis Moria: Ruins of Mora")
    window.geometry("600x650")
    window.resizable(False, False)
    window.configure(background="black")

    canvas = tk.Canvas(window, width=600, height=650, bg="black", highlightthickness=0)
    canvas.pack()

    manager = GameManager(window, canvas)
    manager.show_menu()

    window.mainloop()


if __name__ == "__main__":
    main()
