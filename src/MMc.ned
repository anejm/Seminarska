package seminarska1;

import org.omnetpp.queueing.PassiveQueue;
import org.omnetpp.queueing.Source;
import org.omnetpp.queueing.Sink;
import org.omnetpp.queueing.Server;

network MMc {
	parameters:
	    int c = default(4);
	
	submodules:
	    source: Source {
			@display("p=60,75");
	    }
	    queue: PassiveQueue {
			@display("p=200,75");
        }

        server[c]: Server {
			@display("p=300,75");
        }

        sink: Sink {
 			@display("p=340,75");
        }

    connections:
        source.out --> queue.in++;

        for i=0..c-1 {
            queue.out++ --> server[i].in++;
            server[i].out --> sink.in++;
        }
}
