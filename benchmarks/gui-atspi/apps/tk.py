"""A Tk window with the button «Save»: tk.py EFFECT_FILE."""
import sys
import tkinter

root = tkinter.Tk()
root.title("Spike Tk")
tkinter.Button(root, text="Save", command=lambda: open(sys.argv[1], "w").write("clicked")).pack()
root.mainloop()
