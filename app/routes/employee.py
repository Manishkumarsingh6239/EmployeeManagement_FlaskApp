from flask import Blueprint, request, redirect, url_for, render_template
from sqlalchemy import or_

from app.models.employee import Employee

employee_bp = Blueprint("employee", __name__)

PER_PAGE = 5

# @employee_bp.route("/employee_home")
# def employee_list():
#     return "Employee List"

# @employee_bp.route("/employee/add")
# def add_employee():
#     return "Add Employee"

# @employee_bp.route("/employee/update")
# def update_employee():
#     return "Update Employee"

# @employee_bp.route("/employee/delete")
# def delete_employee():
#     return "Delete Employee"

# @employee_bp.route("/employee/<int:id>")
# def getEmployeebyId(id):
#     return f"Employee : {id}"

@employee_bp.route("/employee/<int:id>/<string:name>")
def searchByNameId(id, name):
    return f"ID : {id} Name : {name}"

# query parameter : filtering/ sorting  ?

@employee_bp.route("/employee")
def displaySpecific():
    department = request.args.get("department")
    page = request.args.get("page")

    return f"Department : {department} Page : {page}"

@employee_bp.route("/employeeDepartment")
def gotodept():
    return redirect(url_for("department.departmentHome"))


# request 

# get and post

@employee_bp.route("/employee/register")
def register_employee():

    return render_template("add_employee.html")

@employee_bp.route("/employee/list")
def employee_list():

    search = request.args.get("search", "", type=str).strip()
    department = request.args.get("department", "", type=str).strip()
    min_salary = request.args.get("min_salary", type=float)
    max_salary = request.args.get("max_salary", type=float)
    sort_by = request.args.get("sort", "id", type=str)

    query = Employee.query

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Employee.name.ilike(search_term),
                Employee.email.ilike(search_term),
                Employee.department.ilike(search_term),
            )
        )

    if department:
        query = query.filter(Employee.department == department)

    if min_salary is not None:
        query = query.filter(Employee.salary >= min_salary)

    if max_salary is not None:
        query = query.filter(Employee.salary <= max_salary)

    if sort_by == "name":
        query = query.order_by(Employee.name.asc())
    elif sort_by == "salary":
        query = query.order_by(Employee.salary.desc())
    else:
        query = query.order_by(Employee.id.asc())

    total_records = query.count()

    page = request.args.get("page", 1, type=int)
    if page < 1:
        page = 1

    total_pages = max(1, (total_records + PER_PAGE - 1) // PER_PAGE)
    if total_records and page > total_pages:
        page = total_pages

    offset = (page - 1) * PER_PAGE
    employees = query.offset(offset).limit(PER_PAGE).all()

    departments = [
        row.department
        for row in Employee.query.with_entities(Employee.department).distinct().all()
        if row.department
    ]

    return render_template(
        "employee.html",
        employees=employees,
        current_page=page,
        total_pages=total_pages,
        total_records=total_records,
        search=search,
        department_filter=department,
        min_salary=min_salary,
        max_salary=max_salary,
        sort_by=sort_by,
        departments=departments,
    )


from app.models import db

@employee_bp.route("/employee/add", methods=["POST", "GET"])
def employeeAdd():

    if request.method == "POST":

        employee = Employee(
            name = request.form["name"],
            email = request.form["email"],
            password = request.form["password"],
            salary = request.form["salary"],
            department = request.form["department"]
        )

        #database query
        db.session.add(employee)
        #run the query
        db.session.commit()

        return redirect(url_for("employee.employee_list"))
    
    return render_template("add_employee.html")

#get specific employee
@employee_bp.route("/employee/employeeDetail/<int:id>", methods=["GET"])
def employeeDetail(id):

    employee = Employee.query.get_or_404(id)

    return render_template("employee_detail.html", employee = employee)


@employee_bp.route("/employee/employeeUpdate/<int:id>", methods=["POST", "GET"])
def employeeUpdate(id):

    employee = Employee.query.get_or_404(id)

    if request.method == "POST":

        employee.name = request.form["name"]
        employee.email = request.form["email"]
        employee.password = request.form["password"]
        employee.salary = request.form["salary"]
        employee.department = request.form["department"]

        db.session.commit()

        return redirect(url_for("employee.employee_list"))

    return render_template("update_employee.html", employee=employee)


@employee_bp.route("/employee/employeeDelete/<int:id>")
def employeeDelete(id):

    employee = Employee.query.get_or_404(id)

    db.session.delete(employee)
    db.session.commit()

    return redirect(url_for("employee.employee_list"))

#advance crud operation

#pagination
#sorting
#filtering
#searching
