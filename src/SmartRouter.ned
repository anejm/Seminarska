package seminarska1;

simple SmartRouter
{
    parameters:
        @display("i=block/routing");
        string routingAlgorithm @enum("random","roundRobin","shortestQueue","bestOfTwo") = default("random");
    gates:
        input in[];
        output out[];
}
