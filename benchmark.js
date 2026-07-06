import http from "k6/http";

export const options = {
    vus: 10,
    iterations: 10,
};

export default function () {
    const res = http.post(
        "http://host.docker.internal:8000/jobs",
        JSON.stringify({
            user_id: 1
        }),
        {
            headers: {
                "Content-Type": "application/json",
            },
        }
    );

    console.log(res.status);
}