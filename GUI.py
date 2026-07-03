import customtkinter as ctk

ctk.set_appearance_mode('dark')
ctk.set_default_color_theme('blue')

gui = ctk.CTk()
gui.title('Face-Attendance-System')
gui.geometry('500x300')

regist_btn = ctk.CTkButton(gui, text='Đăng kí').pack(pady=(100, 10))

att_btn = ctk.CTkButton(gui, text='Chấm công').pack(pady=10)

gui.mainloop()

