package src

import (
	"encoding/json"
	"log"
	"net/http"
	"strconv"
	"time"

	"github.com/prometheus/client_golang/prometheus"
	"github.com/prometheus/client_golang/prometheus/promhttp"
)

type IngestReq struct {
	N       int    `json:"n"`
	Payload string `json:"payload"`
}

// API wraps dependencies for HTTP handlers.
type API struct {
	broker      *Broker
	reqCounter  *prometheus.CounterVec
	pubCounter  prometheus.Counter
	pubLatency  prometheus.Histogram
	inflight    prometheus.Gauge
	servicePort string
}

func NewAPI(b *Broker, port string) *API {
	reqCounter := prometheus.NewCounterVec(
		prometheus.CounterOpts{Name: "api_requests_total", Help: "Total HTTP requests."},
		[]string{"path"},
	)
	pubCounter := prometheus.NewCounter(prometheus.CounterOpts{Name: "api_published_total", Help: "Messages published."})
	pubLatency := prometheus.NewHistogram(prometheus.HistogramOpts{
		Name:    "api_publish_latency_seconds",
		Help:    "Publish latency per message.",
		Buckets: prometheus.DefBuckets,
	})
	inflight := prometheus.NewGauge(prometheus.GaugeOpts{Name: "api_inflight_requests", Help: "Inflight HTTP requests."})

	prometheus.MustRegister(reqCounter, pubCounter, pubLatency, inflight)

	return &API{
		broker:      b,
		reqCounter:  reqCounter,
		pubCounter:  pubCounter,
		pubLatency:  pubLatency,
		inflight:    inflight,
		servicePort: port,
	}
}

func (api *API) Start() error {
	http.HandleFunc("/healthz", func(w http.ResponseWriter, _ *http.Request) {
		_, _ = w.Write([]byte(`{"ok":true}`))
	})
	http.Handle("/metrics", promhttp.Handler())

	http.HandleFunc("/ingest", func(w http.ResponseWriter, r *http.Request) {
		api.reqCounter.WithLabelValues("/ingest").Inc()
		api.inflight.Inc()
		defer api.inflight.Dec()

		var req IngestReq
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			http.Error(w, "invalid json", 400)
			return
		}
		if req.N <= 0 {
			req.N = 1
		}

		body, _ := json.Marshal(map[string]any{
			"ts":      time.Now().UnixNano(),
			"payload": req.Payload,
		})

		start := time.Now()
		for i := 0; i < req.N; i++ {
			if err := api.broker.Publish(body); err != nil {
				http.Error(w, err.Error(), 503)
				return
			}
		}
		api.pubCounter.Add(float64(req.N))
		api.pubLatency.Observe(time.Since(start).Seconds())

		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`{"accepted":` + strconv.Itoa(req.N) + `}`))
	})

	log.Printf("🚀 Go API running on :%s", api.servicePort)
	return http.ListenAndServe(":"+api.servicePort, nil)
}
