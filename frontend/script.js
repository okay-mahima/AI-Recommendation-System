const $ = id => document.getElementById(id);

async function loadOptions() {
  const data = await (await fetch("/api/options")).json();
  for (const group of ["skills", "interests"]) {
    $(group).innerHTML = data[group]
      .map(v => `<label><input type="checkbox" value="${v}"> ${v}</label>`).join("");
  }
}

const picked = group => [...$(group).querySelectorAll(":checked")].map(c => c.value);

$("go").onclick = async () => {
  $("results").innerHTML = "";
  try {
    const res = await fetch("/api/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ skills: picked("skills"), interests: picked("interests") })
    });
    const data = await res.json();
    if (!res.ok) { $("heading").textContent = data.error; return; }
    $("heading").textContent = `Top careers for ${$("name").value || "you"}`;
    $("results").innerHTML = data.results.map(r => `
      <article>
        <h3>${r.Career}: ${r["Match %"]}% match</h3>
        <div class="bar"><div style="width:${r["Match %"]}%"></div></div>
        <p><b>Skills you have:</b> ${r.Have.join(", ") || "none yet"}</p>
        <p><b>Missing skills:</b> ${r.Missing.join(", ") || "none"}</p>
        <p><b>Typical education:</b> ${r.education}</p>
        <p><b>Recommended courses:</b> ${r.courses}</p>
        <b>Career roadmap:</b><ol>${r.roadmap.map(s => `<li>${s}</li>`).join("")}</ol>
      </article>`).join("");
  } catch {
    $("heading").textContent = "Could not reach the server. Please try again.";
  }
};

loadOptions();