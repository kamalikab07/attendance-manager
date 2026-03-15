import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from database import connect


class AttendanceManager(tk.Tk):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand=True)

        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        for F in (StartPage, NewRecord, ManageAttendance,
                  DeleteRecord, EditRecord, AddSubjects, TodayData):

            frame = F(container, self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(StartPage)

    def show_frame(self, cont):
        frame = self.frames[cont]
        frame.tkraise()


class StartPage(tk.Frame):

    def __init__(self, parent, controller):
        super().__init__(parent)

        label = tk.Label(
            self,
            text="ATTENDANCE MANAGEMENT SYSTEM",
            font=("Times", 26)
        )
        label.pack()

        tk.Button(self, text="Add new record", height=2, width=20,
                  command=lambda: controller.show_frame(NewRecord)).pack()

        tk.Button(self, text="Manage attendance", height=2, width=20,
                  command=lambda: controller.show_frame(ManageAttendance)).pack()

        tk.Button(self, text="Delete record", height=2, width=20,
                  command=lambda: controller.show_frame(DeleteRecord)).pack()

        tk.Button(self, text="Edit record", height=2, width=20,
                  command=lambda: controller.show_frame(EditRecord)).pack()


class NewRecord(tk.Frame):

    def __init__(self, parent, controller):
        super().__init__(parent)

        tk.Label(self, text="New Record", font=("Times", 24)).pack()

        tk.Label(self,
                 text="If you want a new record, previous one will be deleted. Continue?",
                 font=("Times", 14)).pack()

        tk.Button(self, text="YES", height=2, width=20,
                  command=lambda: controller.show_frame(AddSubjects)).pack()

        tk.Button(self, text="NO", height=2, width=20,
                  command=lambda: controller.show_frame(StartPage)).pack()


class ManageAttendance(tk.Frame):

    def __init__(self, parent, controller):
        super().__init__(parent)

        tk.Label(self, text="Manage Attendance", font=("Times", 24)).pack()

        tk.Button(self, text="Show status", height=2, width=20,
                  command=self.showstatus).pack()
        
        tk.Button(self, text="Export Attendance (CSV)", height=2, width=20,
                  command=self.export_csv).pack()

        tk.Button(self, text="Today's data", height=2, width=20,
                  command=lambda: controller.show_frame(TodayData)).pack()

        tk.Button(self, text="Back to home", height=2, width=20,
                  command=lambda: controller.show_frame(StartPage)).pack()

    def showstatus(self):

        from database import connect

        try:
            conn = connect()
            cur = conn.cursor()

            cur.execute("SELECT * FROM attable")

            window = tk.Toplevel(self)
            window.title("Attendance Dashboard")
            window.geometry("400x300")

            table = ttk.Treeview(window)

            table["columns"] = ("Subject", "Attendance")

            table.column("#0", width=0, stretch=tk.NO)
            table.column("Subject", anchor=tk.CENTER, width=150)
            table.column("Attendance", anchor=tk.CENTER, width=150)

            table.heading("#0", text="")
            table.heading("Subject", text="Subject")
            table.heading("Attendance", text="Attendance %")

            for row in cur:

                attended = row[2]
                bunked = row[3]

                if attended + bunked == 0:
                    percentage = 0
                else:
                    percentage = int((attended / (attended + bunked)) * 100)

                if percentage < 75:
                    display = f"{percentage}% ⚠ LOW"
                else:
                    display = f"{percentage}%"

                table.insert("", "end", values=(row[1], display))

            table.pack(expand=True, fill="both")

            conn.close()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def export_csv(self):

        import csv
        from database import connect

        try:
            conn = connect()
            cur = conn.cursor()

            cur.execute("SELECT * FROM attable")

            import os

            file_path = os.path.join(os.path.dirname(__file__), "attendance_report.csv")

            with open(file_path, "w", newline="") as file:
                writer = csv.writer(file)

                writer.writerow(["Subject", "Attendance %"])

                for row in cur:

                    attended = row[2]
                    bunked = row[3]

                    if attended + bunked == 0:
                        percentage = 0
                    else:
                        percentage = int((attended / (attended + bunked)) * 100)

                    writer.writerow([row[1], percentage])

            conn.close()

            messagebox.showinfo("Success", "Attendance exported to attendance_report.csv")

        except Exception as e:
            messagebox.showerror("Error", str(e))


class DeleteRecord(tk.Frame):

    def __init__(self, parent, controller):
        super().__init__(parent)

        tk.Label(self, text="Delete Record", font=("Times", 24)).pack()

        tk.Button(self, text="YES", height=2, width=20,
                  command=self.delrecord).pack()

        tk.Button(self, text="Back to home", height=2, width=20,
                  command=lambda: controller.show_frame(StartPage)).pack()

    def delrecord(self):
        conn = connect()
        cur = conn.cursor()
        cur.execute("DROP TABLE IF EXISTS attable")
        conn.commit()
        conn.close()

        messagebox.showinfo("Alert", "Records Deleted")


class EditRecord(tk.Frame):

    def __init__(self, parent, controller):
        super().__init__(parent)

        tk.Label(self, text="Edit Record", font=("Times", 24)).pack()

        tk.Label(self, text="Subject ID").pack()
        self.subid = tk.Entry(self)
        self.subid.pack()

        tk.Label(self, text="Attended").pack()
        self.attended = tk.Entry(self)
        self.attended.pack()

        tk.Label(self, text="Bunked").pack()
        self.bunked = tk.Entry(self)
        self.bunked.pack()

        tk.Button(self, text="Update", height=2, width=20,
                  command=self.update).pack()

        tk.Button(self, text="Back", height=2, width=20,
                  command=lambda: controller.show_frame(StartPage)).pack()

    def update(self):

        try:
            i = int(self.subid.get())
            p = int(self.attended.get())
            b = int(self.bunked.get())

            conn = connect()
            cur = conn.cursor()

            cur.execute("UPDATE attable SET attended=?, bunked=? WHERE subid=?",
                        (p, b, i))

            conn.commit()
            conn.close()

            messagebox.showinfo("Updated", "Record Updated")

        except Exception as e:
            messagebox.showerror("Error", str(e))


class AddSubjects(tk.Frame):

    def __init__(self, parent, controller):
        super().__init__(parent)

        tk.Label(self,
                 text="Add subject names separated by commas",
                 font=("Times", 16)).pack()

        self.text = tk.Text(self, width=40, height=3)
        self.text.pack()

        tk.Button(self, text="Add Subjects",
                  command=self.addsub).pack()

        tk.Button(self, text="Back",
                  command=lambda: controller.show_frame(StartPage)).pack()

    def addsub(self):

        subjects = self.text.get("1.0", tk.END).strip().split(",")

        conn = connect()
        cur = conn.cursor()

        cur.execute("DROP TABLE IF EXISTS attable")

        cur.execute("""
        CREATE TABLE attable(
            subid INTEGER,
            subject TEXT,
            attended INTEGER,
            bunked INTEGER
        )
        """)

        sid = 1

        for sub in subjects:
            cur.execute("INSERT INTO attable VALUES (?, ?, ?, ?)",
                        (sid, sub.strip(), 0, 0))
            sid += 1

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Subjects Added")


class TodayData(tk.Frame):

    def __init__(self, parent, controller):
        super().__init__(parent)

        tk.Label(self, text="Enter Today's Attendance", font=("Times", 24)).pack()

        tk.Label(self, text="Subject ID").pack()
        self.subid = tk.Entry(self)
        self.subid.pack()

        tk.Label(self, text="Attended").pack()
        self.attended = tk.Entry(self)
        self.attended.pack()

        tk.Label(self, text="Bunked").pack()
        self.bunked = tk.Entry(self)
        self.bunked.pack()

        tk.Button(self, text="Add Record",
                  command=self.addrecord).pack()

        tk.Button(self, text="Back",
                  command=lambda: controller.show_frame(StartPage)).pack()

    def addrecord(self):

        try:
            i = int(self.subid.get())
            p = int(self.attended.get())
            b = int(self.bunked.get())

            conn = connect()
            cur = conn.cursor()

            cur.execute("SELECT attended, bunked FROM attable WHERE subid=?",
                        (i,))
            row = cur.fetchone()

            new_attended = row[0] + p
            new_bunked = row[1] + b

            cur.execute("UPDATE attable SET attended=?, bunked=? WHERE subid=?",
                        (new_attended, new_bunked, i))

            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Attendance Added")

        except Exception as e:
            messagebox.showerror("Error", str(e))

from database import create_tables

def main():
    create_tables()
    app = AttendanceManager()
    app.title("Attendance Management System")
    app.mainloop()


if __name__ == "__main__":
    main()