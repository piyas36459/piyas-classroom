let questions = [];
let timer = null;
let time = 0;

fetch("/questions")
  .then((res) => res.json())
  .then((data) => {
    questions = data;
    time = questions.length * 60;
    showQuestions();
    startTimer();
  });

function showQuestions() {
  const questionsContainer = document.getElementById("questions");
  if (!questionsContainer) return;

  if (questions.length === 0) {
    questionsContainer.innerHTML = "<h3>No questions available right now!</h3>";
    return;
  }

  let html = "";
  questions.forEach((q, index) => {
    html += `
        <div class="question-card">
            <h3>${index + 1}. ${q.question}</h3>
            ${q.options
              .map(
                (op, i) => `
                <label style="display:block; margin: 8px 0; cursor:pointer;">
                    <input type="radio" name="q${index}" value="${i + 1}">
                    ${op}
                </label>
            `
              )
              .join("")}
        </div>
        <hr>
    `;
  });
  questionsContainer.innerHTML = html;
}

function startTimer() {
  const timerElement = document.getElementById("timer");

  timer = setInterval(function () {
    let minutes = Math.floor(time / 60);
    let seconds = time % 60;

    let formattedMinutes = minutes < 10 ? "0" + minutes : minutes;
    let formattedSeconds = seconds < 10 ? "0" + seconds : seconds;

    if (timerElement) {
      timerElement.textContent = `${formattedMinutes}:${formattedSeconds}`;
    }

    if (time <= 0) {
      clearInterval(timer);
      alert("Time is up!");
      submitExam();
    }
    time--;
  }, 1000);
}

function submitExam() {
  if (timer) clearInterval(timer);

  let score = 0;
  questions.forEach((q, index) => {
    let ans = document.querySelector(`input[name="q${index}"]:checked`);
    if (ans && Number(ans.value) === q.answer) {
      score++;
    }
  });

  const studentName = document.getElementById("studentName").innerText;
  const studentId = document.getElementById("studentId").innerText;

  localStorage.setItem("score", score);
  localStorage.setItem("total", questions.length);

  fetch("/save_result", {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body:
      "student_name=" + encodeURIComponent(studentName) +
      "&student_id=" + encodeURIComponent(studentId) +
      "&score=" + score +
      "&total=" + questions.length,
  }).then(() => {
    window.location.href = "/result";
  });
}

// Security: Prevent context menu & copy
document.addEventListener("contextmenu", (e) => e.preventDefault());
document.addEventListener("copy", (e) => e.preventDefault());