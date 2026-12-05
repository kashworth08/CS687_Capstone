// Dashboard for client comapny managers

import {useEffect, useState} from "react";
import {useMsal} from "@azure/msal-react";

function ManagerDashboard() {
    const {instance, accounts} = useMsal();
    const account = accounts[0];
    const [company, setCompany] = useState(null);
    const [policies, setPolicies] = useState([]);
    const [error, setError] = useState("");
    const [isLoading, setIsLoading] = useState(true);
    const [policyStatus, setPolicyStatus] = useState([]);
    const [employees, setEmployees] = useState([]);
    const [selectedPolicy, setSelectedPolicy] = useState("");
    const [selectedEmployees, setSelectedEmployees] = useState([]);
    const[policyName, setPolicyName] = useState("");
    const [policyVersion, setPolicyVersion] = useState("1.0");
    const [policyDescription, setPolicyDescription] = useState("");
    const [policyFile, setPolicyFile] = useState(null);
    const [uploadMessage, setUploadMessage] = useState("");
    const [isUploading, setIsUploading] = useState(false);
    const [deleteMessage, setDeleteMessage] = useState("");
    const [publishMessage, setPublishMessage] = useState("");
    const [assignmentMessage, setAssignmentMessage] = useState("");

    useEffect(() => {
        const loadManagerData = async () => {
            if (!account) {
                setIsLoading(false);
                return;
            }

            try {
                const tokenResponse = await instance.acquireTokenSilent({
                    scopes: [
                        "api://8989d510-753a-484e-aace-b9094acf917a/access_as_user"
                    ],
                    account: account
                });

                const headers = {
                    Authorization: `Bearer ${tokenResponse.accessToken}`
                };

                const companyResponse = await fetch(
                    "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/my-company",
                    {headers}
                );

                const companyData = await companyResponse.json();

                if (!companyResponse.ok) {
                    throw new Error(companyData.detail || "Unable to load company.");
                }

                setCompany(companyData);

                const employeeResponse = await fetch(
                    "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/my-company/employees",
                    {headers}
                );

                const employeeData = await employeeResponse.json();

                if (!employeeResponse.ok) {
                    throw new Error(employeeData.detail || "Unable to load employees.");
                }

                setEmployees(employeeData);

                const policyResponse = await fetch(
                    "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/policies",
                    {headers}
                );

                const policyData = await policyResponse.json();

                if (!policyResponse.ok) {
                    throw new Error(policyData.detail || "Unable to load policies.");
                }

                setPolicies(policyData);

                const statusResponse = await fetch(
                    "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/my-company/policy-status",
                    {headers}
                );

                const statusData = await statusResponse.json();

                if (!statusResponse.ok) {
                    throw new Error(statusData.detail || "Unable to load policy acknowledgment status.");
                }
                
                console.log("Policy status data:", statusData);
                setPolicyStatus(statusData);

            } catch (error) {
                console.error("Manager dashboard loading error:", error);
                setError(error.message);
            } finally {
                setIsLoading(false);
            }
        };

        loadManagerData();
    }, [instance, account]);

    const handlePolicyUpload = async (event) => {
        event.preventDefault();
        setUploadMessage("");
        setIsUploading(true);

        try {
            const tokenResponse = await instance.acquireTokenSilent({
                scopes: [
                    "api://8989d510-753a-484e-aace-b9094acf917a/access_as_user"
                ],
                account: account
            });

            const formData = new FormData();
            formData.append("name", policyName);
            formData.append("version", policyVersion);
            formData.append("description", policyDescription);
            formData.append("pdf_file", policyFile);

            const response = await fetch(
                "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/policies",
                {
                    method: "POST",
                    headers: {
                        Authorization: `Bearer ${tokenResponse.accessToken}`
                    },
                    body: formData
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Unable to upload policy.");
            }

            setUploadMessage("Policy created successfully!");

            const policyResponse = await fetch(
                "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/policies",
                {
                    headers: {
                        Authorization: `Bearer ${tokenResponse.accessToken}`
                    }
                }
            );

            const updatedPolicies = await policyResponse.json();

            if(!policyResponse.ok) {
                throw new Error("Policy was created, but the list could not refresh.");
            }

            setPolicies(updatedPolicies);
            setPolicyName("");
            setPolicyVersion("1.0");
            setPolicyDescription("");
            setPolicyFile(null);

        } catch(error) {
            console.error("Policy upload error:", error);
            setUploadMessage(`Error: ${error.message}`);
        } finally {
            setIsUploading(false);
        }
    };

    const handleEmployeeSelection = (employeeId) => {
        setSelectedEmployees((previousSelected) =>
            previousSelected.includes(employeeId) ? previousSelected.filter((id) => id !== employeeId) : [...previousSelected, employeeId]
        );
    };

    const handlePolicyAssignment = async () => {
        if (!selectedPolicy || selectedEmployees.length === 0) {
            setAssignmentMessage("Please select a policy and at least one employee.");
            return;
        }

        setAssignmentMessage("");

        try {
            const tokenResponse = await instance.acquireTokenSilent({
                scopes: [
                    "api://8989d510-753a-484e-aace-b9094acf917a/access_as_user"
                ],
                account: account
            });

            const response = await fetch(
                `https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/policies/${selectedPolicy}/assign`,
                {
                    method: "POST",
                    headers: {
                        Authorization: `Bearer ${tokenResponse.accessToken}`,
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(selectedEmployees)
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Unable to assign policy.");
            }

            setAssignmentMessage("Policy assigned successfully!");
            setSelectedEmployees([]);
        } catch (error) {
            console.error("Policy assignment error:", error);
            setAssignmentMessage(`Error: ${error.message}`);
        }
    };

    const handlePolicyDelete = async (policyId) => {
        const confirmed = window.confirm(
            "Are you sure you want to delete this policy?"
        );

        if (!confirmed) {
            return;
        }

        setDeleteMessage("");

        try {
            const tokenResponse = await instance.acquireTokenSilent({
                scopes: [
                    "api://8989d510-753a-484e-aace-b9094acf917a/access_as_user"
                ],
                account: account
            });

            const response = await fetch(
                `https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/policies/${policyId}`,
                {
                    method: "DELETE",
                    headers: {
                        Authorization: `Bearer ${tokenResponse.accessToken}`
                    }
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Unable to delete policy.");
            }

            setPolicies((currentPolicies) =>
            currentPolicies.filter(
                (policy) => policy.policy_id !==  policyId
            ));

            setDeleteMessage("Policy deleted successfully!");
        
        } catch (error) {
            console.error("Policy deletion error:", error);
            setDeleteMessage(`Error: ${error.message}`);
        }
    };

    const handlePolicyPublish = async (policyId) => {
        const confirmed = window.confirm(
            "Are you sure you want to publish this policy?"
        );

        if (!confirmed) {
            return;
        }

        setPublishMessage("");

        try {
            const tokenResponse = await instance.acquireTokenSilent({
                scopes: [
                    "api://8989d510-753a-484e-aace-b9094acf917a/access_as_user"
                ],
                account: account
            });

            const response = await fetch(
                `https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/policies/${policyId}/publish`,
                {
                    method: "PATCH",
                    headers: {
                        Authorization: `Bearer ${tokenResponse.accessToken}`
                    }
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Unable to publish policy.");
            }

            setPolicies((currentPolicies) =>
                currentPolicies.map((policy) =>
                    policy.policy_id === policyId ? {...policy, status: "Published"}:policy));

            setPublishMessage("Policy published successfully!");
        } catch (error) {
            console.error("Policy publishing error:", error);
            setPublishMessage(`Error: ${error.message}`);
        }
    };

    return (
        <main className = "app">
            <header className = "app-header">
                <h1>
                    HR Management Portal
                </h1>
                <p>
                    Company policy management workspace
                </p>
            </header>

            <section className = "welcome">
                <h2>
                    Manager Dashboard
                </h2>
                <p>
                    Manage company policies, view employees, and track policy acknowledgments.
                </p>
            </section>

            <section className = "company-section">
                <h2>
                    My Company
                </h2>
                {isLoading && <p>
                    Loading company information...</p>}
                
                {error && <p>
                    {error}</p>}

                {!isLoading && company && (
                    <div>
                        <h3>
                            {company.name}
                        </h3>
                        <p>
                            Industry: {company.industry}
                        </p>
                        <p>
                            Address: {company.address}
                        </p>
                        <p>
                            Phone: {company.phone}
                        </p>
                    </div>
                )}
            </section>

            <section className = "employees-section">
                <h2>
                    My Employees
                </h2>
                {isLoading && <p>
                    Loading employees...</p>}

                {!isLoading && employees.length > 0 && (
                    <div>
                        {employees.map((employee) => (
                            <article key = {employee.employee_id} className = "employee-card">
                                <h3>
                                    {employee.first_name} {employee.last_name}
                                </h3>
                                <p>
                                    Email: {employee.email}
                                </p>
                                <p>
                                    Job Title: {employee.job_title}
                                </p>
                                <p>
                                    Department: {employee.department}
                                </p>
                            </article>
                        ))}
                    </div>
                )}
            </section>

            <section className = "upload-section">
                <h2>
                    Upload a New Policy!
                </h2>

                <form onSubmit = {handlePolicyUpload}>
                    <div>
                        <label>
                            Policy Name
                        </label>
                        <input
                            type = "text"
                            value = {policyName}
                            onChange = {(event) => setPolicyName(event.target.value)}
                            required
                            />
                    </div>

                    <div>
                        <label>
                            Version
                        </label>
                        <input
                            type = "text"
                            value = {policyVersion}
                            onChange = {(event) => setPolicyVersion(event.target.value)}
                            required
                            />
                    </div>

                    <div>
                        <label>
                            Description
                        </label>
                        <textarea
                            value = {policyDescription}
                            onChange = {(event) => setPolicyDescription(event.target.value)}
                            />
                    </div>

                    <div>
                        <label>
                            Policy PDF
                        </label>
                        <input
                            type = "file"
                            accept = ".pdf,application/pdf"
                            onChange = {(event) => setPolicyFile(event.target.files[0])}
                            required
                            />
                    </div>

                    <button type = "submit" disabled = {isUploading}>
                        {isUploading ? "Uploading..." : "Create Policy"}
                    </button>

                    {uploadMessage && <p>
                        {uploadMessage}
                        </p>}
                </form>
            </section>

            <section className = "policies-section">
                <h2>
                    Policies
                </h2>

                {isLoading && <p>
                    Loading policies...
                    </p>}

                {error && <p>
                    {error}
                    </p>}
                
                {!isLoading && !error && policies.length === 0 && (
                    <p>
                        No policies have been created yet.
                    </p>
                )}

                {!isLoading && policies.length > 0 && (
                    <div>
                        {policies.map((policy) => (
                            <article key = {policy.policy_id} className = "policy-card">
                                <h3>
                                    {policy.name}
                                </h3>
                                <p>
                                    Company: {policy.company_name}
                                </p>
                                <p>
                                    {policy.description}
                                </p>
                                <p>
                                    Version: {policy.version}
                                </p>
                                <p>
                                    Status: {policy.status}
                                </p>
                                <p>
                                    File: {policy.file_name}
                                </p>
                                {policy.status === "Draft" && (
                                    <button
                                    type = "button"
                                    onClick = {() => handlePolicyPublish(policy.policy_id)}
                                    >
                                        Publish Policy
                                </button>
                        )}
                                <button type = "button"
                                    onClick = {() => handlePolicyDelete(policy.policy_id)}>
                                        Delete Policy
                                    </button>
                            </article>
                        ))}
                    </div>
                )}
            </section>

            <section className = "assignment-section">
                <h2>
                    Assign Policies to employees
                </h2>
                <label>
                    Select a Published Policy:
                </label>
                <select
                    value = {selectedPolicy}
                    onChange = {(event) => {
                        setSelectedPolicy(event.target.value);
                        setSelectedEmployees([]);
                    }}
                >
                    <option value = "">
                        Choose a policy
                    </option>

                    {policies.filter((policy) => policy.status === "Published").map((policy) => (
                        <option key = {policy.policy_id} value = {policy.policy_id}>
                            {policy.name} - {policy.company_name}
                        </option>
                    ))}
                </select>
                {selectedPolicy && (
                    <>
                    <div>
                        <h3>
                            Select Employees:
                        </h3>

                        {employees.map((employee) => (
                            <label key = {employee.employee_id}>
                                <input type = "checkbox" checked = {selectedEmployees.includes(employee.employee_id)}
                                onChange = {() => handleEmployeeSelection(employee.employee_id)}/>
                                {employee.first_name} {employee.last_name}
                            </label>
                        ))}
                    </div>

                    <button type = "button" onClick = {handlePolicyAssignment} disabled = {!selectedPolicy || selectedEmployees.length === 0}>
                        Assign Policy
                    </button>

                    {assignmentMessage && ( <p>
                        {assignmentMessage}
                        </p>)}
                        </>
                )}
            </section>

            <section className = "policy-status-selection">
                <h2>
                    Policy Acknowledgment Status
                </h2>

                {isLoading && <p>
                    Loading acknowledgment status...</p>}

                {!isLoading && policyStatus.length === 0 && (
                    <p>
                        No policy assignments found.
                    </p>
                )}

                {!isLoading && policyStatus.length >0 && (
                    <div>
                        {policyStatus.map((item) => (
                            <article key = {item.assignment_id} className = "policy-status-card">
                                <h3>
                                    {item.policy_name}
                                </h3>
                                <p>
                                    Employee: {item.employee_name}
                                </p>
                                <p>
                                    Version: {item.version}
                                </p>
                                <p> 
                                    Status: {item.acknowledged ? "Acknowledged" : "Pending"}
                                </p>
                                <p>
                                    Assigned: {item.assigned_at ? new
                                    Date(item.assigned_at).toLocaleDateString() : "N/A"}
                                </p>
                                {item.due_date && (
                                    <p>
                                        Due: {new Date(item.due_date).toLocaleDateString()}
                                    </p>
                                )}
                                {item.acknowledged_at && (
                                    <p>
                                        Acknowledged: {new Date(item.acknowledged_at).toLocaleString()}
                                    </p>
                                )}
                            </article>
                        ))}
                    </div>
                )}
            </section>
            {deleteMessage && <p>
                {deleteMessage}
                </p>}
            {publishMessage && <p>
                {publishMessage}
                </p>}
        </main>
    );
}

export default ManagerDashboard;