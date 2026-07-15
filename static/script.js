const API_URL = "http://localhost:5000/api";

// Store the API address used for all requests
const studentForm = document.getElementById("studentForm");
const studentTable = document.getElementById("studentTable");
const studentId = document.getElementById("studentId");
const fullName = document.getElementById("fullName");
const email = document.getElementById("email");
const phone = document.getElementById("phone");
const course = document.getElementById("course");
const searchInput = document.getElementById("searchInput");
const submitBtn = document.getElementById("submitBtn");
const cancelBtn = document.getElementById("cancelBtn");
const formTitle = document.getElementById("formTitle");
const totalStudents = document.getElementById("totalStudents");
const pythonCount = document.getElementById("pythonCount");
const javaCount = document.getElementById("javaCount");
const mernCount = document.getElementById("mernCount");
const otherCount = document.getElementById("otherCount");

// Load data as soon as the page is ready
document.addEventListener("DOMContentLoaded", () => {
    loadStudents();
    loadDashboard();
});
// Fetch all students from the backend
async function loadStudents() {
    try {
        const response = await fetch(`${API_URL}/students`);
        const data = await response.json();

        if (!response.ok) throw new Error(data.message || "Unable to load students.");
        if (data.success) displayStudents(data.students);
    } catch (error) {
        console.error(error);
        alert(error.message || "Unable to connect to server.");
    }
}
function escapeAttribute(value) {
    return String(value)
        .replace(/&/g, "&amp;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

studentTable.addEventListener("click", (event) => {
    const editButton = event.target.closest(".edit-btn");
    if (editButton) {
        editStudent(
            Number(editButton.dataset.id),
            editButton.dataset.name,
            editButton.dataset.email,
            editButton.dataset.phone,
            editButton.dataset.course
        );
        return;
    }

    const deleteButton = event.target.closest(".delete-btn");
    if (deleteButton) {
        deleteStudent(Number(deleteButton.dataset.id));
    }
});

// Show the student list inside the table
function displayStudents(students) {
    studentTable.innerHTML = "";

    if (students.length === 0) {
        studentTable.innerHTML = `
            <tr>
                <td colspan="6">No Students Found</td>
            </tr>
        `;
        return;
    }

    students.forEach((student) => {
        studentTable.innerHTML += `
            <tr>
                <td>${student.full_name}</td>
                <td>${student.email}</td>
                <td>${student.phone}</td>
                <td>${student.course}</td>
                <td>${student.enrolled_on}</td>
                <td>
                    <button class="edit-btn" data-id="${student.id}" data-name="${escapeAttribute(student.full_name)}" data-email="${escapeAttribute(student.email)}" data-phone="${escapeAttribute(student.phone)}" data-course="${escapeAttribute(student.course)}">Edit</button>
                    <button class="delete-btn" data-id="${student.id}">Delete</button>
                </td>
            </tr>
        `;
    });
}
// Update the dashboard cards with counts from the backend
async function loadDashboard() {
    try {
        const response = await fetch(`${API_URL}/stats`);
        const data = await response.json();

        if (!data.success) return;

        totalStudents.textContent = data.total_students;
        pythonCount.textContent = 0;
        javaCount.textContent = 0;
        mernCount.textContent = 0;
        otherCount.textContent = 0;

        data.course_stats.forEach((item) => {
            const courseName = item.course.toLowerCase();

            if (courseName === "python") {
                pythonCount.textContent = item.count;
            } else if (courseName === "java") {
                javaCount.textContent = item.count;
            } else if (courseName === "mern") {
                mernCount.textContent = item.count;
            } else {
                otherCount.textContent = Number(otherCount.textContent) + item.count;
            }
        });
    } catch (error) {
        console.error(error);
    }
}
// Handle add and update actions from the form
studentForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    if (
        fullName.value.trim() === "" ||
        email.value.trim() === "" ||
        phone.value.trim() === "" ||
        course.value.trim() === ""
    ) {
        alert("Please fill all fields.");
        return;
    }

    if (!/^\d{10}$/.test(phone.value.trim())) {
        alert("Phone number must be exactly 10 digits.");
        return;
    }

    const studentData = {
        full_name: fullName.value.trim(),
        email: email.value.trim(),
        phone: phone.value.trim(),
        course: course.value.trim(),
    };

    try {
        const method = studentId.value !== "" ? "PUT" : "POST";
        const url = studentId.value !== "" ? `${API_URL}/students/${studentId.value}` : `${API_URL}/students`;

        const response = await fetch(url, {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(studentData),
        });

        const data = await response.json();
        alert(data.message);

        resetForm();
        loadStudents();
        loadDashboard();
    } catch (error) {
        console.error(error);
        alert("Server Error");
    }
});
// Fill the form with existing student data for editing
function editStudent(id, name, mail, mobile, courseName) {
    studentId.value = id;
    fullName.value = name;
    email.value = mail;
    phone.value = mobile;
    course.value = courseName;

    formTitle.textContent = "Edit Student";
    submitBtn.textContent = "Update Student";
    cancelBtn.style.display = "inline-block";

    window.scrollTo({
        top: 0,
        behavior: "smooth",
    });
}

cancelBtn.addEventListener("click", () => {
    resetForm();
});
// Remove a student after confirmation
async function deleteStudent(id) {
    const confirmDelete = confirm("Are you sure you want to delete this student?");
    if (!confirmDelete) return;

    try {
        const response = await fetch(`${API_URL}/students/${id}`, { method: "DELETE" });
        const data = await response.json();

        if (!response.ok) throw new Error(data.message || "Delete failed.");

        alert(data.message);
        loadStudents();
        loadDashboard();
    } catch (error) {
        console.error(error);
        alert("Unable to delete student.");
    }
}
// Filter the student list while the user types
searchInput.addEventListener("keyup", async () => {
    const keyword = searchInput.value.trim();

    if (keyword === "") {
        loadStudents();
        return;
    }

    try {
        const response = await fetch(`${API_URL}/students/search?q=${encodeURIComponent(keyword)}`);
        const data = await response.json();

        if (data.success) displayStudents(data.students);
    } catch (error) {
        console.error(error);
        alert("Search failed.");
    }
});
// Clear the form after saving or canceling
function resetForm() { 
    studentForm.reset();
    studentId.value = "";
    formTitle.textContent = "Add Student";
    submitBtn.textContent = "Add Student";
    cancelBtn.style.display = "none";
}