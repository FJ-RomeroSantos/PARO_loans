// Live preview only. The server validates and calculates everything again.
const loanType = document.getElementById("loanType");
const amountInput = document.getElementById("amount");
const monthsInput = document.getElementById("months");
const errorMessage = document.getElementById("errorMessage");
const requestButton = document.getElementById("requestButton");

function formatMoney(value) {
  return value.toLocaleString("en-US", { style: "currency", currency: "USD" });
}

function showResults(monthly, total, interest) {
  document.getElementById("monthlyPayment").textContent = formatMoney(monthly);
  document.getElementById("totalPayment").textContent = formatMoney(total);
  document.getElementById("totalInterest").textContent = formatMoney(interest);
}

function calculateLoan() {
  // Start clean every time something changes
  errorMessage.textContent = "";
  requestButton.disabled = true;
  showResults(0, 0, 0);

  // The rate and the limits come from the data-* attributes of the option
  const loan = loanType.selectedOptions[0].dataset;
  const hasLoan = loanType.value !== "";

  document.getElementById("annualRate").textContent = hasLoan ? Number(loan.rate) + "%" : "--";
  document.getElementById("amountHelp").textContent = hasLoan
    ? `Min: ${formatMoney(Number(loan.minAmount))} | Max: ${formatMoney(Number(loan.maxAmount))}`
    : "";
  document.getElementById("monthsHelp").textContent = hasLoan
    ? `Min: ${loan.minMonths} | Max: ${loan.maxMonths} months`
    : "";

  if (!hasLoan || amountInput.value === "" || monthsInput.value === "") {
    return;
  }

  const amount = Number(amountInput.value);
  const months = Number(monthsInput.value);

  if (amount < Number(loan.minAmount) || amount > Number(loan.maxAmount)) {
    errorMessage.textContent = "The loan amount is outside the limits.";
    return;
  }

  if (!Number.isInteger(months) || months < Number(loan.minMonths) || months > Number(loan.maxMonths)) {
    errorMessage.textContent = "The loan term is outside the limits.";
    return;
  }

  const monthlyRate = Number(loan.rate) / 100 / 12;
  const monthly = amount * monthlyRate / (1 - Math.pow(1 + monthlyRate, -months));
  const total = monthly * months;

  showResults(monthly, total, total - amount);
  requestButton.disabled = false;
}

loanType.addEventListener("change", calculateLoan);
amountInput.addEventListener("input", calculateLoan);
monthsInput.addEventListener("input", calculateLoan);

// Also run on load, because the browser may restore old values
calculateLoan();
