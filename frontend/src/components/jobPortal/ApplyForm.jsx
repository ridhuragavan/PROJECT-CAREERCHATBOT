import { useState } from "react";
import axios from "axios";

export default function ApplyForm({ jobId }) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");

  const submitApplication = () => {
    axios.post(`http://localhost:8000/jobs/${jobId}/apply`, { applicant_name: name, email })
         .then(() => alert("Application submitted"))
         .catch(() => alert("Failed to submit"));
    setName(""); setEmail("");
  };

  return (
    <div style={{ marginTop: "10px" }}>
      <input value={name} onChange={e => setName(e.target.value)} placeholder="Name" />
      <input value={email} onChange={e => setEmail(e.target.value)} placeholder="Email" />
      <button onClick={submitApplication}>Apply</button>
    </div>
  );
}
