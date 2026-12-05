// Dashboard for employees of client companies

import {useEffect, useState} from "react";
import {useMsal} from "@azure/msal-react";

function EmployeeDashboard() {
    const {instance, accounts} = useMsal();
    const account = accounts[0];

    const [policies, setPolicies] = useState([]);
    const [error, setError] = useState("");
    const [isLoading, setIsLoading] = useState(true);
    const [acknowledgmentMessage, setAcknowledgmentMessage] = useState("");

    useEffect(() => {
        const loadPolicies = async () => {
            try {
                const tokenResponse = await instance.acquireTokenSilent({
                    scopes: ["api://8989d510-753a-484e-aace-b9094acf917a/access_as_user"],
                    account
                });

                const headers = {
                    Authorization: `Bearer ${tokenResponse.accessToken}`
                };
                
                const response = await fetch(
                    "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/my-policies",
                    {headers}
                );

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.detail || "Unable to load your policies.");
                }

                setPolicies(data);
            } catch (error) {
                console.error("Policy loading error:", error);
                setError(error.message);
            } finally {
                setIsLoading(false);
            }
        };

        if (account) {
            loadPolicies();
        }
    }, [account, instance]);

    const handleViewPolicy = async (assignmentId) => {
        const newWindow = window.open("", "blank");
        try {
            const tokenResponse = await instance.acquireTokenSilent({
                scopes: ["api://8989d510-753a-484e-aace-b9094acf917a/access_as_user"],
                account
            });

            const response = await fetch(
                `https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/my-policies/${assignmentId}/document`,
                {
                    headers: {
                        Authorization: `Bearer ${tokenResponse.accessToken}`
                    }
                }
            );

            if (!response.ok) {
                throw new Error("Unable to open policy document.");
            }

            const pdfBlob = await response.blob();
            const pdfUrl = URL.createObjectURL(pdfBlob);

            newWindow.location.href = pdfUrl;
        } catch (error) {
            newWindow.close();
            setError(error.message);
        }
        };

    const handleAcknowledgePolicy = async (assignmentId) => {
        setAcknowledgmentMessage("");
        setError("");

        try {
            const tokenResponse = await instance.acquireTokenSilent({
                scopes: ["api://8989d510-753a-484e-aace-b9094acf917a/access_as_user"],
                account
            });
            
            const response = await fetch(
                `https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/my-policies/${assignmentId}/acknowledge`,
                {
                    method: "POST",
                    headers: {
                        Authorization: `Bearer ${tokenResponse.accessToken}`
                    }
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Unable to acknowledge policy.");
            }

            setAcknowledgmentMessage(data.message);

            setPolicies((currentPolicies) =>
                currentPolicies.map((policy) =>
                    policy.assignment_id === assignmentId ? {
                        ...policy,
                        acknowledged: true,
                        acknowledged_at: data.acknowledged_at
                    } : policy
                )
            );
        } catch (error) {
            setError(error.mesage);
        }
    };

    return (
        <main className = "app">
            <header className = "app-header">
                <h1>
                    HR Management Portal
                </h1>
                <p>
                    Employee policy workspace
                </p>
            </header>

            <section className = "welcome">
                <h2>
                    Employee Dashboard
                </h2>
                <p>
                    View your assigned policies, read policy documents, and acknowledge them.
                </p>
            </section>

            <section className = "policies-section">
                <h2>
                    My Assigned Policies
                </h2>

                {acknowledgmentMessage && (
                    <p>
                        {acknowledgmentMessage}
                    </p>
                )}

                {isLoading && (
                    <p>
                        Loading your policies...
                    </p>
                )}

                {error && (
                    <p>
                        {error}
                    </p>
                )}

                {!isLoading && !error && policies.length === 0 && (
                    <p>
                        You don't have any assigned policies yet.
                    </p>
                )}
                {!isLoading && !error && policies.length >0 && (
                    <div className = "policy-list">
                    {policies.map((policy) => (
                        <article key = {policy.assignment_id} className = "policy-card">
                            <h3>
                                {policy.name}
                            </h3>
                            <p>
                                {policy.description}
                            </p>
                            <p>
                                Version: {policy.version}
                            </p>
                            <p>
                                Status: {policy.acknowledged ? "Acknowledged" : "Pending"}
                            </p>
                            <button type = "button" onClick = {() => handleViewPolicy(policy.assignment_id)}>
                                View Policy PDF
                            </button>
                            {!policy.acknowledged && (
                                <button type = "button" onClick = {() => handleAcknowledgePolicy(policy.assignment_id)}>
                                    Acknowledge Policy
                                </button>
                            )}
                            <p>
                                Assigned: {policy.assigned_at ? new Date(policy.assigned_at).toLocaleDateString() : "N/A?"}
                            </p>
                            {policy.due_date && (
                                <p>
                                    Due: {new Date(policy.due_date).toLocaleDateString()}
                                </p>
                            )}

                            {policy.acknowledged_at && (
                                <p>
                                    Acknowledged: {new Date(policy.acknowledged_at).toLocaleString()}
                                </p>
                            )}
                        </article>
                    ))}
                    </div>
                )}
            </section>
        </main>
    );
}

export default EmployeeDashboard;