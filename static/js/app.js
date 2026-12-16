const EMAILS_PER_PAGE = 10;

let allEmails = [];
let filteredEmails = [];

let currentPage = 1;
let currentFilter = "all";


function updateText(elementId, value) {

    const element =
        document.getElementById(elementId);

    if (element) {
        element.textContent = value;
    }
}


function formatDate(dateValue) {

    if (!dateValue) {
        return "Not available";
    }

    const date = new Date(dateValue);

    if (Number.isNaN(date.getTime())) {
        return dateValue;
    }

    return date.toLocaleString(
        "en-IN",
        {
            dateStyle: "medium",
            timeStyle: "short"
        }
    );
}


function createTableCell(value) {

    const cell =
        document.createElement("td");

    cell.textContent =
        value === null ||
        value === undefined ||
        value === ""
            ? "-"
            : value;

    return cell;
}


function createStatusCell(status) {

    const cell =
        document.createElement("td");

    const badge =
        document.createElement("span");

    badge.textContent =
        status || "UNKNOWN";

    badge.classList.add(
        "status-badge",

        `status-${(status || "unknown")
            .toLowerCase()
            .replaceAll("_", "-")}`
    );

    cell.appendChild(badge);

    return cell;
}


/*
    Display only the emails belonging
    to the current page.
*/
function displayEmails() {

    const tableBody =
        document.getElementById(
            "recent-emails-body"
        );

    tableBody.replaceChildren();

    if (filteredEmails.length === 0) {

        const row =
            document.createElement("tr");

        const cell =
            document.createElement("td");

        cell.colSpan = 6;

        cell.textContent =
            "No emails found for this category.";

        row.appendChild(cell);

        tableBody.appendChild(row);

        updatePagination();

        return;
    }


    const startIndex =
        (currentPage - 1) *
        EMAILS_PER_PAGE;

    const endIndex =
        startIndex +
        EMAILS_PER_PAGE;


    const pageEmails =
        filteredEmails.slice(
            startIndex,
            endIndex
        );


    pageEmails.forEach((email) => {

        const row =
            document.createElement("tr");


        row.appendChild(
            createTableCell(
                email.id
            )
        );


        row.appendChild(
            createTableCell(
                email.sender_email
            )
        );


        row.appendChild(
            createTableCell(
                email.subject
            )
        );


        row.appendChild(
            createTableCell(
                email.summary
            )
        );


        row.appendChild(
            createStatusCell(
                email.status
            )
        );


        row.appendChild(
            createTableCell(
                formatDate(
                    email.received_at
                )
            )
        );


        tableBody.appendChild(row);
    });


    updatePagination();
}


function updatePagination() {

    const totalEmails =
        filteredEmails.length;

    const totalPages =
        Math.ceil(
            totalEmails /
            EMAILS_PER_PAGE
        );


    const previousButton =
        document.getElementById(
            "previous-page"
        );

    const nextButton =
        document.getElementById(
            "next-page"
        );


    previousButton.disabled =
        currentPage <= 1;


    nextButton.disabled =
        currentPage >= totalPages ||
        totalPages === 0;


    if (totalEmails === 0) {

        updateText(
            "pagination-info",
            "Showing 0 emails"
        );

    } else {

        const start =
            (currentPage - 1) *
            EMAILS_PER_PAGE + 1;


        const end =
            Math.min(
                currentPage *
                EMAILS_PER_PAGE,

                totalEmails
            );


        updateText(
            "pagination-info",

            `Showing ${start}-${end} of ${totalEmails}`
        );
    }


    createPageNumbers(totalPages);
}


function createPageNumbers(totalPages) {

    const container =
        document.getElementById(
            "page-numbers"
        );


    container.replaceChildren();


    for (
        let page = 1;
        page <= totalPages;
        page++
    ) {

        const button =
            document.createElement(
                "button"
            );


        button.type = "button";

        button.textContent = page;

        button.classList.add(
            "page-number"
        );


        if (page === currentPage) {

            button.classList.add(
                "active-page"
            );
        }


        button.addEventListener(
            "click",
            () => {

                currentPage = page;

                displayEmails();
            }
        );


        container.appendChild(
            button
        );
    }
}


/*
    KPI filtering
*/
function filterEmails(filter) {

    currentFilter = filter;
    currentPage = 1;


    if (filter === "pending") {

        filteredEmails =
            allEmails.filter(
                email =>
                    email.status ===
                    "PENDING_APPROVAL"
            );


        updateText(
            "email-section-title",
            "Pending Approval Emails"
        );


        updateText(
            "email-section-description",
            "Emails waiting for WhatsApp approval"
        );

    }

    else if (filter === "approved") {

        filteredEmails =
            allEmails.filter(
                email =>
                    email.status ===
                        "APPROVED" ||
                    email.status ===
                        "SENT"
            );


        updateText(
            "email-section-title",
            "Approved Replies"
        );


        updateText(
            "email-section-description",
            "Emails that were approved or sent"
        );

    }

    else if (filter === "rejected") {

        filteredEmails =
            allEmails.filter(
                email =>
                    email.status ===
                    "REJECTED"
            );


        updateText(
            "email-section-title",
            "Rejected Replies"
        );


        updateText(
            "email-section-description",
            "Emails whose draft replies were rejected"
        );

    }

    else {

        filteredEmails =
            [...allEmails];


        updateText(
            "email-section-title",
            "Important Emails"
        );


        updateText(
            "email-section-description",
            "All important emails detected by the monitoring agents"
        );
    }


    updateActiveCard();

    displayEmails();
}


function updateActiveCard() {

    const cards =
        document.querySelectorAll(
            ".dashboard-filter"
        );


    cards.forEach((card) => {

        if (
            card.dataset.filter ===
            currentFilter
        ) {

            card.classList.add(
                "active"
            );

        } else {

            card.classList.remove(
                "active"
            );
        }
    });
}


async function loadDashboard() {

    const refreshButton =
        document.getElementById(
            "refresh-dashboard"
        );


    if (refreshButton) {

        refreshButton.disabled = true;

        refreshButton.textContent =
            "Loading...";
    }


    updateText(
        "dashboard-status",
        "Updating dashboard..."
    );


    try {

        const response =
            await fetch(
                "/api/dashboard",
                {
                    method: "GET",

                    headers: {
                        "Accept":
                            "application/json"
                    },

                    cache: "no-store"
                }
            );


        const result =
            await response.json();


        if (
            !response.ok ||
            !result.success
        ) {

            throw new Error(
                result.message ||
                "Unable to load dashboard"
            );
        }


        const data =
            result.data;


        updateText(
            "important-emails-count",
            data.important_emails
        );


        updateText(
            "pending-approval-count",
            data.pending_approval
        );


        updateText(
            "approved-replies-count",
            data.approved_replies
        );


        updateText(
            "rejected-replies-count",
            data.rejected_replies
        );


        allEmails =
            data.all_emails || [];


        /*
            Keep the currently selected
            KPI filter after refresh.
        */
        filterEmails(
            currentFilter
        );


        updateText(
            "dashboard-status",
            "Dashboard connected to MySQL."
        );


        updateText(
            "last-updated",

            new Date()
                .toLocaleTimeString(
                    "en-IN"
                )
        );

    }

    catch (error) {

        console.error(
            "Dashboard loading error:",
            error
        );


        updateText(
            "dashboard-status",

            `Dashboard error: ${error.message}`
        );
    }

    finally {

        if (refreshButton) {

            refreshButton.disabled =
                false;

            refreshButton.textContent =
                "Refresh";
        }
    }
}


document.addEventListener(
    "DOMContentLoaded",
    () => {

        /*
            KPI card clicks
        */
        const cards =
            document.querySelectorAll(
                ".dashboard-filter"
            );


        cards.forEach((card) => {

            card.addEventListener(
                "click",
                () => {

                    filterEmails(
                        card.dataset.filter
                    );
                }
            );
        });


        /*
            Previous page
        */
        document
            .getElementById(
                "previous-page"
            )
            .addEventListener(
                "click",
                () => {

                    if (
                        currentPage > 1
                    ) {

                        currentPage--;

                        displayEmails();
                    }
                }
            );


        /*
            Next page
        */
        document
            .getElementById(
                "next-page"
            )
            .addEventListener(
                "click",
                () => {

                    const totalPages =
                        Math.ceil(
                            filteredEmails.length /
                            EMAILS_PER_PAGE
                        );


                    if (
                        currentPage <
                        totalPages
                    ) {

                        currentPage++;

                        displayEmails();
                    }
                }
            );


        /*
            Refresh button
        */
        const refreshButton =
            document.getElementById(
                "refresh-dashboard"
            );


        if (refreshButton) {

            refreshButton
                .addEventListener(
                    "click",
                    loadDashboard
                );
        }


        /*
            Initial load
        */
        loadDashboard();


        /*
            Auto refresh every 10 seconds
        */
        setInterval(
            loadDashboard,
            10000
        );
    }
);