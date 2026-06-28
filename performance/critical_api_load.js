import http from 'k6/http';
import { check } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 5 },
    { duration: '1m', target: 10 },
    { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<500'],
  },
};

export default function () {
  const baseUrl = __ENV.SDET_BASE_URL;
  const endpoint = __ENV.SDET_K6_ENDPOINT || __ENV.SDET_SCENARIO_ENDPOINT;
  const token = __ENV.SDET_AUTH_TOKEN;

  if (!baseUrl || !endpoint) {
    throw new Error('SDET_BASE_URL and SDET_K6_ENDPOINT are required');
  }

  const headers = {
    Accept: 'application/json',
  };

  if (token) {
    headers.Authorization = `Token ${token}`;
  }

  const response = http.get(`${baseUrl}${endpoint}`, { headers });

  check(response, {
    'status is 200': (result) => result.status === 200,
    'response is not empty': (result) => result.body && result.body.length > 0,
  });
}
