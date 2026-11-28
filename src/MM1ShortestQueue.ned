package seminarska1;

import org.omnetpp.queueing.Queue;
import org.omnetpp.queueing.Source;
import org.omnetpp.queueing.Sink;

network MM1ShortestQueue
{
    parameters:
        int c = default(4);

    submodules:
        source: Source;
        router: SmartRouter2;
        queue[c]: Queue;
        sink: Sink;

    connections:
        source.out --> router.in++;

        for i=0..c-1 {
            router.out++ --> queue[i].in++;
            queue[i].out --> sink.in++;
        }
}