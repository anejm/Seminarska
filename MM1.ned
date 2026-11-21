package seminarska;

import org.omnetpp.queueing.Router;
import org.omnetpp.queueing.Source;
import org.omnetpp.queueing.Queue;
import org.omnetpp.queueing.Server;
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
        	@display("p=200,175");
        }

        queue[c]: Queue {
            parameters:
                capacity = -1;
                fifo = true;
            	@display("p=350,75");
        }

        server[c]: Server {
            parameters:
                serviceTime = exponential(1s);
            	@display("p=450,75");
        }

        sink: Sink {
            @display("p=520,175");
        }

    connections:
        source.out --> router.in++;

        for i=0..c-1 {
            router.out++ --> queue[i].in++;
            queue[i].out --> server[i].in++;
            server[i].out --> sink.in++;
        }
}