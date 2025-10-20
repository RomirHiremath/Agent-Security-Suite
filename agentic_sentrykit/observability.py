"""Observability setup for OpenTelemetry and Prometheus."""

import os
from typing import Optional
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from prometheus_client import Counter, Histogram, start_http_server, REGISTRY


# Global tracer and metrics
_tracer: Optional[trace.Tracer] = None
_metrics_initialized = False


def init_otel(endpoint: str, service_name: str = "agentic-sentrykit") -> None:
    """Initialize OpenTelemetry tracing."""
    global _tracer
    
    if not endpoint:
        return
    
    # Create resource
    resource = Resource.create({
        "service.name": service_name,
        "service.version": "0.1.0",
    })
    
    # Create tracer provider
    provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(provider)
    
    # Create OTLP exporter
    exporter = OTLPSpanExporter(endpoint=endpoint)
    
    # Add span processor
    span_processor = BatchSpanProcessor(exporter)
    provider.add_span_processor(span_processor)
    
    # Get tracer
    _tracer = trace.get_tracer(__name__)


def get_tracer() -> trace.Tracer:
    """Get the global tracer instance."""
    global _tracer
    if _tracer is None:
        # Create a no-op tracer if not initialized
        provider = TracerProvider()
        trace.set_tracer_provider(provider)
        _tracer = trace.get_tracer(__name__)
    return _tracer


def start_prometheus(port: str = "9095", host: str = "0.0.0.0") -> None:
    """Start Prometheus metrics server."""
    global _metrics_initialized
    
    if _metrics_initialized:
        return
    
    try:
        port_int = int(port)
        start_http_server(port_int, addr=host)
        _metrics_initialized = True
    except Exception as e:
        print(f"Failed to start Prometheus server: {e}")


def get_metrics() -> "Metrics":
    """Get metrics instance."""
    return Metrics()


class Metrics:
    """Prometheus metrics for AgenticSentryKit."""
    
    def __init__(self):
        self._counters = {}
        self._histograms = {}
        self._registry = REGISTRY
    
    def counter(self, name: str, labels: Optional[dict] = None) -> Counter:
        """Get or create a counter metric."""
        key = f"{name}:{labels or {}}"
        if key not in self._counters:
            labelnames = list(labels.keys()) if labels else []
            self._counters[key] = Counter(
                name, 
                f"Counter for {name}",
                labelnames=labelnames,
                registry=self._registry
            )
        counter = self._counters[key]
        if labels:
            return counter.labels(**labels)
        return counter
    
    def histogram(self, name: str, labels: Optional[dict] = None) -> Histogram:
        """Get or create a histogram metric."""
        key = f"{name}:{labels or {}}"
        if key not in self._histograms:
            labelnames = list(labels.keys()) if labels else []
            self._histograms[key] = Histogram(
                name,
                f"Histogram for {name}",
                labelnames=labelnames,
                registry=self._registry
            )
        histogram = self._histograms[key]
        if labels:
            return histogram.labels(**labels)
        return histogram
