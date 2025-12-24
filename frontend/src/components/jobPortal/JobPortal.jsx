// src/components/jobPortal/JobPortal.jsx
import React, { useEffect, useState } from "react";
import axios from "axios";
import ApplyForm from "./ApplyForm";

export default function JobPortal() {
  const [jobs, setJobs] = useState([]); // initialize as empty array
  const [ws, setWs] = useState(null);

  // Fetch jobs from API on mount
  useEffect(() => {
    axios
      .get("http://localhost:8000/jobs")
      .then((res) => {
        if (Array.isArray(res.data)) setJobs(res.data);
        else setJobs([]);
      })
      .catch((err) => {
        console.error("Failed to fetch jobs:", err);
        setJobs([]);
      });
  }, []);

  // Setup WebSocket for real-time updates
  useEffect(() => {
    const socket = new WebSocket("ws://localhost:8000/ws/jobs");
    socket.onmessage = (event) => {
      try {
        const newJob = JSON.parse(event.data);
        setJobs((prev) => [newJob, ...prev]); // prepend new job
      } catch (e) {
        console.error("Invalid job data from WebSocket:", e);
      }
    };
    socket.onopen = () => console.log("WebSocket connected");
    socket.onerror = (err) => console.error("WebSocket error:", err);
    setWs(socket);

    return () => {
      socket.close();
    };
  }, []);

  return (
    <div className="job-portal" style={{ marginTop: 20 }}>
      <h2 className="heading">Job Listings</h2>
      {jobs.length === 0 ? (
        <p>No jobs available at the moment.</p>
      ) : (
        <div className="job-list">
          {jobs.map((job) => (
            <div key={job.id} className="job-card" style={{ border: "1px solid #ccc", padding: 10, marginBottom: 10 }}>
              <h3>{job.title}</h3>
              <p>{job.company}</p>
              <ApplyForm jobId={job.id} />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
