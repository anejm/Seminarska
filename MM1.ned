import org.omnetpp.queueing.Router;
import org.omnetpp.queueing.Source;
import org.omnetpp.queueing.Queue;
import org.omnetpp.queueing.Sink;

network MM1
{
    parameters:
        int c = default(4);

    submodules:
        source: Source {
            @display("p=60,175");
        }

        router: Router {
            parameters:
                routingAlgorithm = "random";
                @display("p=200,175");
        }

        queue[c]: Queue {
            parameters:
                serviceTime = exponential(1s);
                capacity = -1;
                fifo = true;
            	@display("p=350,75");
        }

        sink: Sink {
            @display("p=520,175");
        }

    connections:
        source.out --> router.in++;

        for i=0..c-1 {
            router.out++ --> queue[i].in++;
            queue[i].out --> sink.in++;
        }
}