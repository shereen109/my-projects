tasks = []

# اسم الملف اللي هيتم حفظ المهام فيه
FILENAME = "tasks.txt"

def load_tasks():
    try:
        with open(FILENAME, "r", encoding="utf-8") as file:
            for line in file:
                tasks.append(line.strip())
    except FileNotFoundError:
        # لو الملف مش موجود، نبدأ بقائمة فاضية
        pass

def save_tasks():
    with open(FILENAME, "w", encoding="utf-8") as file:
        for task in tasks:
            file.write(task + "\n")

def show_menu():
    print("\n----- قائمة المهام -----")
    print("1. عرض المهام")
    print("2. إضافة مهمة")
    print("3. حذف مهمة")
    print("4. إنهاء")

def show_tasks():
    if not tasks:
        print("لا توجد مهام حاليًا.")
    else:
        print("\nالمهام الحالية:")
        for i, task in enumerate(tasks, start=1):
            print(f"{i}. {task}")

def add_task():
    task = input("أدخل المهمة الجديدة: ")
    tasks.append(task)
    save_tasks()
    print("✔️ تم إضافة المهمة بنجاح!")

def delete_task():
    show_tasks()
    if tasks:
        try:
            num = int(input("أدخل رقم المهمة التي تريد حذفها: "))
            if 1 <= num <= len(tasks):
                removed = tasks.pop(num - 1)
                save_tasks()
                print(f"🗑️ تم حذف المهمة: {removed}")
            else:
                print("⚠️ رقم غير صحيح.")
        except ValueError:
            print("⚠️ من فضلك أدخل رقم صحيح.")

# تحميل المهام عند تشغيل البرنامج
load_tasks()

while True:
    show_menu()
    choice = input("اختر رقم من القائمة: ")

    if choice == "1":
        show_tasks()
    elif choice == "2":
        add_task()
    elif choice == "3":
        delete_task()
    elif choice == "4":
        print("📌 تم إنهاء البرنامج. إلى اللقاء!")
        break
    else:
        print("⚠️ اختيار غير صحيح. حاول مرة أخرى.")
